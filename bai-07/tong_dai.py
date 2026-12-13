from collections import deque


class SupportDesk:
    def __init__(self):
        self.waiting = deque()
        self.recent = deque(maxlen=3)

    def add(self, code):
        self.waiting.append(code)

    def add_urgent(self, code):
        self.waiting.appendleft(code)

    def serve(self):
        if len(self.waiting) == 0:
            return None
        code = self.waiting.popleft()
        self.recent.appendleft(code)
        return code

    def recent_list(self):
        return list(self.recent)


if __name__ == "__main__":
    desk = SupportDesk()
    for code in ("YC01", "YC02", "YC03"):
        desk.add(code)
    desk.add_urgent("GAP1")
    print("Phục vụ:", [desk.serve() for _ in range(3)])
    desk.add("YC04")
    print("Phục vụ:", desk.serve(), desk.serve(), desk.serve())
    print("3 yêu cầu gần nhất:", desk.recent_list())
