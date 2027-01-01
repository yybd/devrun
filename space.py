"""What deleting a folder would free, for diskwatch. Reads where the content of files lies on the disk, and never the content itself.

Two files can share one place: a clone (cp -c, pnpm, uv) or a second name of the same file. Such a place comes back only when
the last file that uses it is deleted, so the size of a folder is not what comes back. To know, every file of the disk that may
share is looked up, also outside the folders that are measured. Of those only one thing is kept: that somebody outside uses the place.

macOS keeps the same figure for one file (ATTR_CMNEXT_PRIVATESIZE in `man 2 getattrlist`), and none for a folder."""
import ctypes
import fcntl
import os
import struct
import time
from array import array
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait

DATA = "/System/Volumes/Data"  # the volume behind /Users, /Library, /private and the others
OUTSIDE = 0  # the owner of every file that is in no measured folder; the folders are 1, 2, 3…
SLICE = 0.3  # seconds of work in one task, so that a large folder is divided between the processes

# <sys/attr.h>: what is asked of each name in a folder, in the order of the answer
RETURNED, ERROR, NAME, TYPE, FLAGS, ID = 0x80000000, 0x20000000, 1, 8, 0x40000, 0x2000000
LINKS, ALLOCATED, PRIVATE, EXTENDED = 1, 4, 8, 0x200
IS_FILE, IS_FOLDER, MAY_SHARE, ONLINE_ONLY = 1, 2, 1, 0x40000000
ASK = struct.pack("=HHIIIII", 5, 0, RETURNED | ERROR | NAME | TYPE | FLAGS | ID, 0, 0, LINKS | ALLOCATED, PRIVATE | EXTENDED)
HEAD, FOLDER, FILE = struct.Struct("=I5I"), struct.Struct("=iII"), struct.Struct("=iIIIQIq")
SHARING, PLACE = struct.Struct("=qQ"), struct.Struct("=Iqq")
F_LOG2PHYS_EXT, SEEK_HOLE, SEEK_DATA = 65, 3, 4
ROOM = 1 << 18

libc = ctypes.CDLL(None, use_errno=True)
room = None


def prepare():
    """Of each process: never bring a file back from iCloud, and never change the time a file was last read."""
    global room
    room = ctypes.create_string_buffer(ROOM)
    libc.setiopolicy_np(3, 0, 1)  # IOPOL_TYPE_VFS_MATERIALIZE_DATALESS_FILES, IOPOL_SCOPE_PROCESS, …_OFF
    libc.setiopolicy_np(2, 0, 1)  # IOPOL_TYPE_VFS_ATIME_UPDATES, IOPOL_SCOPE_PROCESS, …_OFF


def places(folder, name):
    """[start, end, …] of the content of a file on the disk. Empty when it cannot be known."""
    out = []
    try:
        f = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=folder)
    except OSError:
        return out
    try:
        at = 0
        while True:
            at = os.lseek(f, at, SEEK_DATA)  # an error after the last of it
            end = os.lseek(f, at, SEEK_HOLE)
            while at < end:
                _, n, place = PLACE.unpack(fcntl.fcntl(f, F_LOG2PHYS_EXT, PLACE.pack(0, end - at, at)))
                if n <= 0:
                    return []
                out += (place, place + (n + 4095 & ~4095))
                at += n
    except OSError:
        return out
    finally:
        os.close(f)


def look(todo, volume, owners, closed):
    """Go over folders for a short while. ({owner: bytes that are only theirs}, places that may be shared, files with more than one
    name, folders that could not be read, folders left to do)."""
    own, shared, names, unread, until = {}, array("q"), [], [], time.monotonic() + SLICE
    while todo and time.monotonic() < until:
        path, owner = todo.pop()
        try:
            fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        except OSError:
            unread.append(path)
            continue
        try:
            if os.fstat(fd).st_dev != volume:
                continue
            while True:
                count = libc.getattrlistbulk(fd, ASK, room, ROOM, 0x20)  # FSOPT_ATTR_CMN_EXTENDED
                if count <= 0:
                    if count < 0:
                        unread.append(path)
                    break
                raw, at = room, 0
                for _ in range(count):
                    size, common, _, _, file, fork = HEAD.unpack_from(raw, at)
                    p, at = at + 24, at + size
                    if common & ERROR:
                        continue
                    if not file:
                        offset, length, kind = FOLDER.unpack_from(raw, p)
                        if kind == IS_FOLDER:
                            inner = path + b"/" + raw[p + offset:p + offset + length - 1]
                            if inner not in closed:
                                todo.append((inner, owners.get(inner, owner)))
                        continue
                    offset, length, kind, flags, inode, links, bytes_ = FILE.unpack_from(raw, p)
                    if kind != IS_FILE or flags & ONLINE_ONLY:
                        continue
                    name = raw[p + offset:p + offset + length - 1]
                    who = owners.get(path + b"/" + name, owner)
                    private, more = SHARING.unpack_from(raw, p + FILE.size) if fork == PRIVATE | EXTENDED else (bytes_, 0)
                    found = places(fd, name) if more & MAY_SHARE and private < bytes_ else None
                    if links > 1:
                        names.append((inode, links, who, bytes_ if found is None else private if not found else 0, found or ()))
                    elif found:
                        for i in range(0, len(found), 2):
                            shared.extend((found[i], found[i + 1], who))
                    else:  # of a file whose places cannot be read, what macOS says is only its own
                        own[who] = own.get(who, 0) + (bytes_ if found is None else private)
        finally:
            os.close(fd)
    return own, shared.tobytes(), names, unread, todo


def walk(root, owners, closed, workers):
    """look() over a whole tree, in several processes."""
    own, shared, names, unread = {}, array("q"), {}, set()
    volume, top = os.stat(root).st_dev, os.fsencode(root)
    todo = [(top, owners.get(top, OUTSIDE))] + [(p, n) for p, n in owners.items() if any(p.startswith(c + b"/") for c in closed)]
    with ProcessPoolExecutor(workers, initializer=prepare) as pool:
        jobs = {pool.submit(look, todo, volume, owners, closed)}
        while jobs:
            done, jobs = wait(jobs, return_when=FIRST_COMPLETED)
            for job in done:
                o, s, ns, u, rest = job.result()
                for who, n in o.items():
                    own[who] = own.get(who, 0) + n
                shared.frombytes(s)
                unread.update(u)
                for inode, links, who, n, found in ns:
                    names.setdefault(inode, (links, n, found, []))[3].append(who)
                parts = min(workers, len(rest))
                jobs |= {pool.submit(look, rest[i::parts], volume, owners, closed) for i in range(parts)}
    return own, shared, names, unread


def freed(root, folders, closed=(), workers=None):
    """What deleting would free, of folders (or files) in the tree of root: ([bytes of each that nobody else uses, or None when it
    could not be read], {(two or more of them, by their place in the list): bytes that only they use, together}).
    So deleting any set of them frees what is their own, and what is shared by no others."""
    paths = [os.fsencode(p) for p in folders]
    owners = {p: i for i, p in enumerate(paths, 1)}
    own, shared, names, unread = walk(root, owners, {os.fsencode(p) for p in closed}, workers or min(8, os.cpu_count() or 1))
    together, bits = {}, len(paths).bit_length()

    def add(users, n):
        if len(users) == 1:
            who = next(iter(users))
            own[who] = own.get(who, 0) + n
        elif OUTSIDE not in users:
            key = tuple(sorted(w - 1 for w in users))
            together[key] = together.get(key, 0) + n

    starts = [shared[i] << bits | shared[i + 2] for i in range(0, len(shared), 3)]
    ends = [shared[i + 1] << bits | shared[i + 2] for i in range(0, len(shared), 3)]
    for links, n, found, users in names.values():
        users = set(users) if len(users) >= links else {*users, OUTSIDE}  # a name that was not seen is outside
        if n:
            add(users, n)
        for i in range(0, len(found), 2):
            starts += [found[i] << bits | w for w in users]
            ends += [found[i + 1] << bits | w for w in users]
    starts.sort()
    ends.sort()
    now, at, i, mask = {}, 0, 0, (1 << bits) - 1  # the users of the place the sweep is at
    for end in ends:
        while i < len(starts) and starts[i] >> bits < end >> bits:
            place, who = starts[i] >> bits, starts[i] & mask
            if place > at:
                if now:
                    add(now, place - at)
                at = place
            now[who] = now.get(who, 0) + 1
            i += 1
        if end >> bits > at:
            add(now, (end >> bits) - at)
            at = end >> bits
        now[end & mask] -= 1
        if not now[end & mask]:
            del now[end & mask]
    return [None if p in unread else own.get(i, 0) for i, p in enumerate(paths, 1)], together
