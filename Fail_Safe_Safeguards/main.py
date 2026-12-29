from agent import Agent


def main():
    print("=" * 45)
    print("DAY 37 - FAIL-SAFE SAFEGUARDS")
    print("=" * 45)

    agent = Agent(max_iterations=5)
    agent.process_task()

    print("\nAgent execution finished safely.")


if __name__ == "__main__":
    main()