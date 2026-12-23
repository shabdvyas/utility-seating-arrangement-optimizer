"""Seat guests at tables maximising friendships, respecting conflicts."""
import itertools
import random


class SeatingOptimizer:
    def __init__(self, guests, table_capacity, likes=None, conflicts=None):
        self.guests = list(guests)
        self.capacity = table_capacity
        self.likes = likes or {}          # (a, b) -> score, order-insensitive
        self.conflicts = {frozenset(p) for p in (conflicts or [])}
        self.n_tables = -(-len(self.guests) // table_capacity)  # ceil

    def pair_score(self, a, b):
        if frozenset((a, b)) in self.conflicts:
            return -100  # hard penalty: effectively forbidden
        return self.likes.get((a, b), self.likes.get((b, a), 0))

    def table_score(self, table):
        return sum(self.pair_score(a, b)
                   for a, b in itertools.combinations(table, 2))

    def total_score(self, seating):
        return sum(self.table_score(t) for t in seating)

    def is_valid(self, seating):
        flat = [g for table in seating for g in table]
        if sorted(flat) != sorted(self.guests):
            return False
        if any(len(t) > self.capacity for t in seating):
            return False
        return all(frozenset((a, b)) not in self.conflicts
                   for t in seating for a, b in itertools.combinations(t, 2))

    def greedy_seed(self):
        """Place each guest at the table where they add most score."""
        seating = [[] for _ in range(self.n_tables)]
        order = sorted(self.guests,
                       key=lambda g: -sum(abs(self.pair_score(g, o))
                                          for o in self.guests if o != g))
        for guest in order:
            best_table, best_gain = None, None
            for table in seating:
                if len(table) >= self.capacity:
                    continue
                gain = sum(self.pair_score(guest, other) for other in table)
                if best_gain is None or gain > best_gain:
                    best_table, best_gain = table, gain
            best_table.append(guest)
        return seating

    def optimise(self, iterations=4000, seed=42):
        """Hill-climb with random swaps/moves from the greedy seed."""
        rng = random.Random(seed)
        seating = [list(t) for t in self.greedy_seed()]
        best = [list(t) for t in seating]
        best_score = self.total_score(seating)
        for _ in range(iterations):
            candidate = [list(t) for t in seating]
            t1, t2 = rng.sample(range(self.n_tables), 2) \
                if self.n_tables > 1 else (0, 0)
            if not candidate[t1]:
                continue
            guest = rng.choice(candidate[t1])
            if candidate[t2] and rng.random() < 0.7:  # swap
                other = rng.choice(candidate[t2])
                candidate[t1].remove(guest)
                candidate[t2].remove(other)
                candidate[t1].append(other)
                candidate[t2].append(guest)
            elif len(candidate[t2]) < self.capacity:  # move
                candidate[t1].remove(guest)
                candidate[t2].append(guest)
            else:
                continue
            score = self.total_score(candidate)
            if score >= self.total_score(seating):
                seating = candidate
                if score > best_score:
                    best, best_score = candidate, score
        return best, best_score


def demo():
    guests = ["Aarav", "Bina", "Chetan", "Divya", "Eshan", "Farah",
              "Gopal", "Heena", "Ishaan", "Jaya", "Kunal", "Leena"]
    likes = {("Aarav", "Bina"): 5, ("Aarav", "Chetan"): 4, ("Bina", "Divya"): 5,
             ("Eshan", "Farah"): 5, ("Farah", "Gopal"): 3, ("Heena", "Ishaan"): 5,
             ("Jaya", "Kunal"): 4, ("Kunal", "Leena"): 5, ("Divya", "Heena"): 3,
             ("Chetan", "Eshan"): 2, ("Gopal", "Jaya"): 3, ("Ishaan", "Leena"): 2}
    conflicts = [("Aarav", "Kunal"), ("Bina", "Farah")]
    optimizer = SeatingOptimizer(guests, table_capacity=4,
                                 likes=likes, conflicts=conflicts)
    greedy = optimizer.greedy_seed()
    print(f"Greedy score: {optimizer.total_score(greedy)}")
    seating, score = optimizer.optimise()
    print(f"Optimised score: {score}  valid: {optimizer.is_valid(seating)}")
    for i, table in enumerate(seating, start=1):
        print(f"  Table {i} (score {optimizer.table_score(table)}): "
              f"{', '.join(sorted(table))}")


if __name__ == "__main__":
    demo()
