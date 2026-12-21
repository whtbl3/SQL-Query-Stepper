def cycle_entry(next_index, head):
    slow = fast = head
    while fast != -1 and next_index[fast] != -1:
        slow = next_index[slow]
        fast = next_index[next_index[fast]]
        if slow == fast:
            slow = head
            while slow != fast:
                slow = next_index[slow]
                fast = next_index[fast]
            return slow
    return -1
