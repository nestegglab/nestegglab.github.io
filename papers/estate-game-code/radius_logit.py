"""Radius-coradius with payoff-weighted (logit) mistakes: a mistake costs the payoff it gives up
(Blume 1993). States: x = number of Bourgeois among N members, y = number of closed groups among G.
Step costs: x+1 costs max(0, -Delta_B), x-1 costs max(0, Delta_B); likewise y with Delta_K."""
import numpy as np, heapq, sim
N, G = 64, 8
def dB(x,y,th,rho): b=x/N; w=1-y/G; return sim.dB(b,w,th,rho)
def dK(x,y,th,rho): b=x/N; w=1-y/G; return sim.dK(b,w,th,rho)
def basin_labels(th, rho):
    lab = {}
    for x in range(N+1):
        for y in range(G+1):
            b,w = sim.run(min(max(x/N,1e-6),1-1e-6), min(max(1-y/G,1e-6),1-1e-6), th, rho, eta=0.2, T=2500)
            lab[x,y] = ('BDE' if w>0.95 else 'PAR' if w<0.05 else 'MIX') if b<0.05 else \
                       ('NET' if w>0.95 else 'CLO' if w<0.05 else 'MIX') if b>0.95 else 'MIX'
    return lab
def dijkstra(src, th, rho):
    dist = {src:0.0}; pq=[(0.0,src)]
    while pq:
        d,(x,y) = heapq.heappop(pq)
        if d>dist[(x,y)]: continue
        for nx,ny,c in [(x+1,y,max(0,-dB(x,y,th,rho))),(x-1,y,max(0,dB(x,y,th,rho))),
                        (x,y+1,max(0,-dK(x,y,th,rho))),(x,y-1,max(0,dK(x,y,th,rho)))]:
            if 0<=nx<=N and 0<=ny<=G and d+c < dist.get((nx,ny),1e18):
                dist[nx,ny]=d+c; heapq.heappush(pq,(d+c,(nx,ny)))
    return dist
def test(th, rho):
    lab = basin_labels(th, rho); bde=(0,0)
    d = dijkstra(bde, th, rho)
    radius = min(v for k,v in d.items() if lab[k]!='BDE')
    corners = {'CLO':(N,G),'PAR':(0,G),'NET':(N,0)}
    cr = {n: min(v for k,v in dijkstra(z,th,rho).items() if lab[k]=='BDE') for n,z in corners.items() if lab[z]==n}
    return radius, cr
if __name__=='__main__':
    print('theta rho | payoff cost to leave BDE | cost to reach BDE from others | BDE unique long-run?')
    for th in [0.0,0.5,0.9]:
        for rho in [0.0,0.8]:
            r,cr = test(th,rho)
            print(f'{th} {rho} | {r:.2f} | {{{", ".join(f"{k}: {v:.2f}" for k,v in cr.items())}}} | {r > max(cr.values())}')
