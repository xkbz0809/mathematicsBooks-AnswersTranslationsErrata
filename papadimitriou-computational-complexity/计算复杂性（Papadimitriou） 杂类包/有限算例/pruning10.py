"""Verify the local deletion lemma on every equality pattern for t <= 3."""
from itertools import product

def partitions(bits):
    def rec(labels):
        i=len(labels)
        if i == len(bits):
            yield labels
            return
        for lab in range(max(labels, default=-1)+2):
            if all(lab!=labs or bits[i]==bits[j] for j,labs in enumerate(labels)):
                yield from rec(labels+(lab,))
    yield from rec(())

for t in range(4):
    tested=0
    for values in product((0,1),repeat=t+2):
        categories = values[1:] + tuple(values[0] or x for x in values[1:])
        for lab in partitions(categories):
            if min(len({label for label,b in zip(lab,categories) if b==i}) for i in (0,1)) > t:
                continue
            u,v=lab[:t+1],lab[t+1:]
            deletes=[j+1 for col in (u,v) for j in range(t+1) if col[j] in col[:j]]
            for k in deletes or [0]:
                assert any(values)==any(values[:k]+values[k+1:]),(values,lab,k)
            tested+=1
    print('t =',t,'admissible patterns =',tested)
