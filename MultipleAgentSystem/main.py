from manager import *

def main():
    print("="*50)
    # print("\nMulti-Agent-System")
    print("\nIntelligent Multi-Agent-System")
    print("="*50)
    task=input("\nEnter your task:")
    # result=run_manager(task)
    state=run_manager(task)

    print("\n"+"="*50)

    print("Research")
    print("="*50)
    print(state["research"])
    print("\n"+"="*50)

    print("Code")
    print("="*50)
    print(state["code"])
    print("\n"+"="*50)

    print("Review")
    print("="*50)
    print(state["review"])


if __name__=="__main__":
    main()






