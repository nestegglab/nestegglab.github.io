"""Ellison's radius-coradius test for the band-dynasty regime, with uniform mistakes.
N members in all (one 'mistake' moves b by 1/N) and G groups (one mistake moves omega by 1/G).
If radius(BDE) > coradius(BDE), BDE is the unique stochastically stable regime (Ellison 2000)."""
import numpy as np, sim
N, G, K = 64, 8, 33                     # members, groups, grid resolution per axis

def classify(theta, rho):
    grid = np.linspace(0.0, 1.0, K)
    lab = np.empty((K,K), object)
    for i,b0 in enumerate(grid):
        for j,w0 in enumerate(grid):
            b,w = sim.run(min(max(b0,1e-6),1-1e-6), min(max(w0,1e-6),1-1e-6), theta, rho, eta=0.2, T=3000)
            lab[i,j] = ('BDE' if w>0.95 else 'PAR' if w<0.05 else 'MIX') if b<0.05 else \
                       ('NET' if w>0.95 else 'CLO' if w<0.05 else 'MIX') if b>0.95 else 'MIX'
    return grid, lab

def cost(p, q):  # mistakes needed to jump from state p=(b,w) to q
    return np.ceil(N*abs(p[0]-q[0]) - 1e-9) + np.ceil(G*abs(p[1]-q[1]) - 1e-9)   # whole mistakes

def radius_coradius(theta, rho):
    grid, lab = classify(theta, rho)
    pts = [(grid[i],grid[j],lab[i,j]) for i in range(K) for j in range(K)]
    bde = (0.0, 1.0)
    radius = min(cost(bde,(b,w)) for b,w,l in pts if l!='BDE')
    corners = {'CLO':(1.0,0.0), 'PAR':(0.0,0.0), 'NET':(1.0,1.0)}
    cr = {}
    for name, z in corners.items():
        if lab[[0,K-1][z[0]==1.0], [0,K-1][z[1]==1.0]] != name: continue   # corner not stable here
        cr[name] = min(cost(z,(b,w)) for b,w,l in pts if l=='BDE')
    return radius, cr

if __name__ == '__main__':
    print('theta rho | radius(BDE) | cost to reach BDE basin from each other stable regime | BDE unique long-run regime?')
    for theta in [0.0,0.5,0.9]:
        for rho in [0.0,0.8]:
            r, cr = radius_coradius(theta, rho)
            co = max(cr.values()) if cr else 0
            print(f'{theta} {rho} | {r:.1f} | {{{", ".join(f"{k}: {v:.1f}" for k,v in cr.items())}}} | {r > co}')
