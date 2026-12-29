from safeguards import SafetyGuard


class Agent:
    def __init__(self, max_iterations=5):
        self.safety_guard = SafetyGuard(max_iterations)

    def process_task(self):
        while self.safety_guard.can_continue():

            if not self.safety_guard.start_iteration():
                break

            iteration = self.safety_guard.current_iteration

            print(f"Iteration {iteration}: Agent is processing...")

            # Simulate one completed task step.
            result = self.execute_task()

            print(f"Result: {result}")

        self.safety_guard.stop()

        print("\nSAFETY STOP: Maximum iteration limit reached")
        print(
            f"Total iterations: "
            f"{self.safety_guard.current_iteration}"
        )

    def execute_task(self):
        """Execute one task step."""
        return "Task step completed"