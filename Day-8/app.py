import logging
import uuid
from langgraph.types import Command
from langgraph.errors import GraphRecursionError

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(message)s",
    handlers=[logging.FileHandler("team.log"), logging.StreamHandler()],
)

from team import graph

print("Type a customer message, or start with 'Owner:' for founder posts. 'quit' to stop.")
while True:
    msg = input("\n> ").strip()
    if msg.lower() == "quit":
        break
    config = {"configurable": {"thread_id": str(uuid.uuid4())}, "recursion_limit": 15}
    try:
        result = graph.invoke({"message": msg, "done": []}, config)
        if "__interrupt__" in result:
            inq = result["__interrupt__"][0].value["inquiry"]
            print(f"OWNER, approve? {inq['name']} · {inq['packs']} x {inq['tier']} · {inq['date']} · Rs {inq['total']}")
            result = graph.invoke(Command(resume=input("yes / no: ")), config)
        print("Varadaivam Bot:", result["reply"])
    except GraphRecursionError:
        print("Varadaivam Bot: Sorry, that took longer than expected. Our Ayurvedic wellness team will reply personally.")
    except Exception:
        logging.getLogger("team").exception("error")
        print("Varadaivam Bot: Sorry, something went wrong. Please try again.")
