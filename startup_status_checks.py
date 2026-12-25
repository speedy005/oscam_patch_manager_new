"""Bounded scheduling of existing independent status checks.

No new probes or verification rules. The caller retains its existing check
function, timeouts, cancellation test and display order.
"""
from concurrent.futures import ThreadPoolExecutor, as_completed


def collect_status_checks(items, probe, cancelled, on_complete):
    items = tuple(items)
    if cancelled():
        return None
    if not items:
        return []
    results = [None] * len(items)
    with ThreadPoolExecutor(max_workers=min(5, len(items)), thread_name_prefix="system-status") as pool:
        futures = {pool.submit(probe, item): i for i, item in enumerate(items)}
        try:
            for future in as_completed(futures):
                if cancelled():
                    return None
                index = futures[future]
                results[index] = future.result()
                on_complete(items[index])
        finally:
            # Running checks retain their original network timeouts.
            for future in futures:
                future.cancel()
    return None if cancelled() else results
