import numpy as np
# Parameters (illustrative)
v, c = 1.0, 2.0          # within-group product value, contest cost (v<c, as in Bowles-Choi)
C = 2.0                  # between-group contest cost
q, H, lam = 0.3, 6.0, 1.0  # prob a group has a bad year, value of help when hit, share of insurance reaching members in good standing
mf = 0.9                 # contestability of fully non-durable goods/estates

def m_of(theta): return mf*(1-theta)          # durable, ownable wealth is easier to delimit -> less contestable
def pi_of(rho):  return q*(1-q)*(1-rho)       # prob one group is hit while its partner is not

def dB(b, w, theta, rho):
    """Payoff advantage of Bourgeois over Civic inside a group (Bowles-Choi eq. 3)
    minus the group insurance a Bourgeois forfeits when his group is open (w = share of open groups;
    homogeneous groups, so a group is open with prob w)."""
    m = m_of(theta)
    return -0.5*(v*(1-m)+c*(1+m)) + b*c - w*w*pi_of(rho)*H*lam

def dK(b, w, theta, rho):
    """Payoff advantage of Closed over Open between groups: the same game one level up.
    The contested good is access to estates in bad years, worth V = pi*H*(1-b): groups whose
    members keep private stores have less to pool. Share of closed groups is 1-w."""
    M = m_of(theta)
    V = pi_of(rho)*H*(1-b)
    return -0.5*(V*(1-M)+C*(1+M)) + (1-w)*C

def run(b0, w0, theta, rho, eta=0.2, T=4000):
    b, w = b0, w0
    for _ in range(T):
        b += eta*b*(1-b)*dB(b,w,theta,rho)
        w += eta*w*(1-w)*(-dK(b,w,theta,rho))
        b, w = min(max(b,1e-9),1-1e-9), min(max(w,1e-9),1-1e-9)
    return b, w

def basin(theta, rho, N=21):
    out = {'BDE':0,'Closed':0,'Other':0}
    for b0 in np.linspace(0.02,0.98,N):
        for w0 in np.linspace(0.02,0.98,N):
            b,w = run(b0,w0,theta,rho)
            if b<0.05 and w>0.95: out['BDE']+=1
            elif b>0.95 and w<0.05: out['Closed']+=1
            else: out['Other']+=1
    tot=N*N
    return {k:round(v/tot,2) for k,v in out.items()}

if __name__=='__main__':
    print('theta rho  BDE  Closed Other')
    for theta in [0.0,0.3,0.5,0.7,0.9]:
        for rho in [0.0,0.5,0.9]:
            r=basin(theta,rho)
            print(f'{theta:4} {rho:4}  {r["BDE"]:4} {r["Closed"]:5} {r["Other"]:5}')
    # stability checks at the corners
    for theta in [0.0,0.9]:
        print('theta',theta,'dB at BDE (b=0,w=1):',round(dB(0,1,theta,0),3),' dK at BDE:',round(dK(0,1,theta,0),3),
              '| dB at Closed (b=1,w=0):',round(dB(1,0,theta,0),3),' dK at Closed:',round(dK(1,0,theta,0),3))
