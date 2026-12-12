"""Original moving coastal scenery for the fictional bakery-run example only."""
from math import sin, pi
from random import Random

def coast(floor, t):
    rng = Random(82)
    y = floor - 380
    tide = 5 * sin(t*1.7)
    sky = f'''<defs>
    <linearGradient id="tideSky" x2="0" y2="1">
      <stop stop-color="#b9e2e8"/><stop offset="1" stop-color="#ffefd0"/>
    </linearGradient>
    <linearGradient id="tideSea" x2="0" y2="1">
      <stop stop-color="#55b5b5"/><stop offset="1" stop-color="#198284"/>
    </linearGradient>
    </defs>
    <rect width="1080" height="{y+3}" fill="url(#tideSky)"/>
    <g transform="translate(0 {y})">
    <circle cx="830" cy="-245" r="151" fill="#ffda77"/>
    <g transform="translate({7*t-20:.1f} 0)" fill="#fff7df" opacity=".8">
    <path d="M518 -165q12 -23 66 -25q37 -63 118 -19q42 -4 57 21q55 -2 70 23Z"/>
    <path d="M-120 -210q45 -36 84 -34q40 -33 81 -15q27 -51 107 -38q42 9 49 43q22 -2 46 28q32 -1 46 16Z"/>
    <path d="M921 -320q15 -24 53 -24q40 -42 93 -27q80 -18 105 51Z"/>
    </g>'''
    birds = ''
    for i,(x,b,scale) in enumerate([(503,-335,1),(570,-369,.64),(548,-294,.48)]):
        h=10+10*sin(3.2*t+i)
        birds+=f'<path transform="translate({x+13*t:.1f} {b+6*sin(1.3*t+i):.1f}) scale({scale})" fill="#173c41" d="M-29 -{h:.1f}Q-11 -{h+1:.1f} 0 -2 Q11 -{h+2:.1f} 29 -{h:.1f} Q9 -4 0 7 Q-5 -3 -29 -{h:.1f}Z"/>'
    sea = f'''<path fill="#90bebe" d="M0 -88Q155 -166 318 -70L550 -17Q682 -40 770 -38L850 -18Q982 -79 1080 -58V60H0Z"/>
    <path fill="#326e72" d="M0 -100Q120 -124 227 -88T400 -29L577 1H0Z"/>
    <path fill="#5b9691" d="M710 1Q795 -6 872 -36Q971 -86 1080 -90V10Z"/>
    <rect y="0" width="1080" height="390" fill="url(#tideSea)"/>
    <g transform="translate({685+t*5:.1f} {37+2*sin(2*t):.1f})">
    <path fill="#fff9db" d="M-6 -66L-7 -8H-41Z M-1 -54L21 -8H-1Z"/>
    <path fill="#1d5252" d="M-45 -4H29L19 4H-38Z"/></g>'''
    for i in range(108):
        x=rng.randrange(1100)
        b=rng.randrange(4,330)
        w=rng.randrange(8,88)
        c='#fff5cd' if 735<x<935 else '#def6e3'
        sea+=f'<path d="M{x+tide*sin(i):.1f} {b}h{w}" stroke="{c}" stroke-width="{1+i%4}" opacity=".{2+i%4}"/>'
    houses=''
    for x,b,k,cols in [(0,33,1.05,7),(820,40,.89,6),(-58,97,1.19,7),(745,128,1.24,6)]:
        for i in range(cols):
            wall=rng.choice(['#feeed6','#f9b083','#eee7ce','#f7ccb5','#fcebd5'])
            roof=rng.choice(['#c96242','#235d62','#cd6041','#347577'])
            top=b-rng.randint(80,137)
            houses+=f'''<g transform="translate({x+i*54*k:.1f} {top}) scale({k})">
            <path d="M0 0L27 -23L56 0V150H0Z" fill="{wall}"/>
            <path d="M42 -13V-29H49V-6L57 0H43Z" fill="{roof}"/>
            <path fill="{roof}" d="M-4 0L27 -27L60 0H51L27 -19L4 0Z"/>
            <path d="M0 0H10V150H0Z" fill="#c08262" opacity=".18"/>
            <path stroke="#26585b" stroke-width="8" d="M18 10V25 M39 10V25 M18 36V52 M39 36V52 M18 65V79 M39 65V79"/></g>'''
    trees=''
    for x,b,scale in [(58,67,1),(110,70,.7),(368,110,.78),(1002,42,.92),(934,94,.66),(1065,103,1.24)]:
        trees+=f'<g transform="translate({x} {b}) scale({scale})"><path d="M0 -214 Q-33 -140 -16 -37 Q0 3 19 -33 Q27 -113 0 -214Z" fill="#225d56"/><path d="M0 -214 Q-34 -73 0 -20 Q-33 -42 -20 -121Z" fill="#184446"/></g>'
    return sky+birds+sea+houses+trees+'''<path fill="#33675b" d="M-60 92Q93 -11 300 94L498 135L584 220H0Z"/>
    <path fill="#275951" d="M630 211Q870 21 1100 94V235H630Z"/>
    <path fill="#ffefd2" d="M0 196H1080V215H0Z"/>
    <path fill="#d2a27a" d="M0 215H1080V228H0Z"/>
    <path fill="#f3d9b8" d="M0 228H1080V283H0Z"/>
    <path fill="#fff3db" d="M0 283H1080V292H0Z"/>
    <path fill="#f6c587" d="M0 292H1080V980H0Z"/>
    <path fill="#ebaf70" d="M0 303H1080V311H0Z"/>
    <path d="M0 409L1080 345V347L0 414ZM120 720L450 294H452L126 720ZM1010 740L740 294H743L1020 740Z" fill="#9f632f" opacity=".21"/>
    </g>'''
