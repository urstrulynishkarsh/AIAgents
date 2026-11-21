from agent import research_agent

# request=("Research what are the job available in AI agents"
#          "and also what are skill requirements")

request=("Research the role of AI agents "
         "in software development. "
         "Identify major use cases, benefits "
         "and limitations.")

answer=research_agent(request,max_steps=6)

print('\nFinal Answer\n')
print(answer)