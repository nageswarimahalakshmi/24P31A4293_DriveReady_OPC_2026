import uuid
from langgraph.types import Command
from graph import graph

while True:
    msg = input("\nCustomer / Wellness Seeker (or 'quit'): ").strip()
    if msg.lower() == "quit":
        break

    config = {"configurable": {"thread_id": str(uuid.uuid4())}}
    try:
        result = graph.invoke({"message": msg}, config)
        if "__interrupt__" in result:
            inq = result["__interrupt__"][0].value["inquiry"]
            print(
                f"\n[FOUNDER APPROVAL] {inq['name']} ({inq['email']}) · {inq['category']} · "
                f"Topic: {inq['topic']} · Qty: {inq['quantity']} · {inq['language']} · Rs {inq['total_inr']}"
            )
            answer = input("Approve? (yes / no): ")
            result = graph.invoke(Command(resume=answer), config)
        print("Varadaivam Agent:", result["reply"])
    except Exception as e:
        print("Varadaivam Agent: Please provide your name, email, pack/consultation category, and hair concern.")
        print("  (debug:", e, ")")
