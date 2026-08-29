"""
Background task executor for Travelogy SmartDesk.

Keeps database and other I/O-heavy operations away from
the Tkinter main/UI thread.
"""

from concurrent.futures import ThreadPoolExecutor

# Small shared pool.
# SQLite operations will normally use one of these workers.
_executor = ThreadPoolExecutor(
    max_workers=2,
    thread_name_prefix="SmartDeskWorker",
)


def run_in_background(task, on_success=None, on_error=None):
    """
    Run a task in the background.

    Parameters
    ----------
    task : callable
        Function to execute in the worker thread.

    on_success : callable, optional
        Called with the task result when successful.
        IMPORTANT: The caller is responsible for ensuring
        UI updates happen on the Tkinter main thread.

    on_error : callable, optional
        Called with the exception if the task fails.
    """

    future = _executor.submit(task)

    def _done(future):
        try:
            result = future.result()

            if on_success:
                on_success(result)

        except Exception as exc:
            if on_error:
                on_error(exc)

    future.add_done_callback(_done)

    return future


def shutdown_background_executor():
    """
    Shut down the background executor cleanly.
    """

    _executor.shutdown(wait=True)
