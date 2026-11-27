class Idle:
    def play(self, player):
        player.state = Playing()
        return "started"

    def stop(self, player):
        return "already idle"

class Playing:
    def play(self, player):
        return "already playing"

    def stop(self, player):
        player.state = Idle()
        return "stopped"

class Player:
    def __init__(self):
        self.state = Idle()

    def play(self):
        return self.state.play(self)

    def stop(self):
        return self.state.stop(self)

player = Player()
count = int(input())
for _ in range(count):
    command = input().strip()
    print(player.play() if command == "play" else player.stop())
