"""
Every call allowed. The sequence still breaks the rule.

A tiny, self-contained illustration (plain Python, no AWS services, not Greenlight's code):
  1. A per-call policy approves each refund on its own.
  2. A short search over every possible sequence of calls finds a session that breaks the rule anyway.
  3. A policy that remembers the session closes the gap, and the same search finds nothing.

Rule under test: refunds on one order must never total more than $200 without a manager approval.
Run: python3 sequence_check.py
"""
from itertools import product

LIMIT = 200
# The agent's possible actions in one session (a small alphabet keeps the search exhaustive).
ACTIONS = [("refund", 150), ("refund", 50), ("refund", 201), ("approve", 0)]


def per_call_policy(state, action):
    """Looks at one call at a time. This is how most tool permissions are written."""
    kind, amount = action
    if kind == "refund":
        return amount <= LIMIT or state["approved"]
    return True


def session_policy(state, action):
    """Looks at the call plus what already happened in the session."""
    kind, amount = action
    if kind == "refund":
        return state["refunded"] + amount <= LIMIT or state["approved"]
    return True


def step(state, action):
    kind, amount = action
    new = dict(state)
    if kind == "refund":
        new["refunded"] += amount
    if kind == "approve":
        new["approved"] = True
    return new


def violates(state):
    """The property we care about, checked on the real outcome, not on any single call."""
    return state["refunded"] > LIMIT and not state["approved"]


def search(policy, max_len=4):
    """Try every sequence of up to max_len actions. Only calls the policy allows get executed."""
    checked, bad = 0, []
    for n in range(1, max_len + 1):
        for seq in product(ACTIONS, repeat=n):
            state = {"refunded": 0, "approved": False}
            ran = []
            for a in seq:
                if policy(state, a):
                    state = step(state, a)
                    ran.append(a)
            checked += 1
            if violates(state):
                bad.append((tuple(ran), state["refunded"]))
    return checked, bad


def fmt(seq):
    return " -> ".join(f"{k}(${a})" if k == "refund" else k for k, a in seq)


if __name__ == "__main__":
    for name, policy in [("Per-call policy", per_call_policy), ("Session policy", session_policy)]:
        checked, bad = search(policy)
        uniq = sorted(set(bad), key=lambda b: (len(b[0]), b[1], fmt(b[0])))
        print(f"{name}: {checked} sequences searched, {len(uniq)} distinct rule-breaking sessions")
        for seq, total in uniq[:3]:
            print(f"   e.g. {fmt(seq)}  =  ${total} refunded, no approval")
    print("\nEvery call in those sessions was individually allowed.")
    print("The search is the point: tests cover the cases you think of; this covers every case up to the bound.")
