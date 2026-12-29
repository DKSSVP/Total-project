class SafetyGuard:
    """
    Controls the maximum number of agent iterations.
    Prevents execution beyond the configured limit.
    """

    def __init__(self, max_iterations=5):
        if max_iterations < 1:
            raise ValueError("Maximum iterations must be at least 1.")

        self.max_iterations = max_iterations
        self.current_iteration = 0
        self.is_stopped = False

    def can_continue(self):
        """Check whether another iteration is permitted."""
        return (
            not self.is_stopped
            and self.current_iteration < self.max_iterations
        )

    def start_iteration(self):
        """Start the next permitted iteration."""
        if not self.can_continue():
            self.is_stopped = True
            return False

        self.current_iteration += 1
        return True

    def stop(self):
        """Stop agent execution safely."""
        self.is_stopped = True

    def get_status(self):
        """Return the current safety status."""
        return {
            "max_iterations": self.max_iterations,
            "current_iteration": self.current_iteration,
            "remaining_iterations": max(
                0, self.max_iterations - self.current_iteration
            ),
            "is_stopped": self.is_stopped,
            "can_continue": self.can_continue()
        }