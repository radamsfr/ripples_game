from simulation.fish import Fish

fish = Fish(position=[2, 3], velocity=[4, 1])

dt = 0.5

for _ in range(5):
    fish.update(dt)
    print(fish.state)