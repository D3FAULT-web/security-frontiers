# Evidence ledger

All links opened 30 December 2026 WIB. Source versions document the intended behavior. The installed kernel and libc are listed separately in environment.lock.

| Source fact | Version and location | Connection to the test |
|---|---|---|
| Linux omits page range copying for a wipe-marked VMA and skips preparation of its anonymous backing. | [Linux v6.12, kernel/fork.c](https://raw.githubusercontent.com/torvalds/linux/v6.12/kernel/fork.c), dup_mmap lines 662–670 and 703–704 | Reason to test for isolation before a child hook. |
| glibc calls the registered child function and advances through increasing registration IDs. | [glibc 2.39-288-gce65d944e3](https://codebrowser.dev/glibc/glibc/posix/register-atfork.c.html#184), register-atfork.c lines 184–214 | Motivation for reversing callback order. |
| WIPEONFORK is for private anonymous pages and persists in the child. DONTFORK omits inheritance. DONTNEED gives private anonymous memory zero-fill semantics on subsequent access. | [Linux man-pages 6.20](https://man7.org/linux/man-pages/man2/madvise.2.html), DESCRIPTION under each flag | Explains why a later sample may miss the difference. |
| Child handlers run in registration order. | [pthread_atfork(3)](https://man7.org/linux/man-pages/man3/pthread_atfork.3.html), RETURN VALUE, online edition accessed above | Defines early and late. |
| MAP_FIXED_NOREPLACE protects against collisions. Older kernels may return a different address. | [mmap(2)](https://man7.org/linux/man-pages/man2/mmap.2.html), MAP_FIXED_NOREPLACE since Linux 4.17, online edition | Rebind must verify the return address. |

**Observed** — all three local traces reproduce the same outcome table. No production bytes were involved. **Inference** — a startup check after all handlers can certify too weak a property. **Unknown** — other kernels, libc versions, allocator copies, descendants, crash dumps, swapping, concurrent threads, alternate process creation paths and real application latencies. No new Linux feature, real-world incident, formal proof or first-discovery claim.
