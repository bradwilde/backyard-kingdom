"""One screen per yard. Ladder centres in tiles. Ledges inclusive.
Two ascent choices per landing. Ladder keys are n normal, b broken refuge,
h hanging, d double and e a lift. A gap is (deck, first missing tile, length).
"""
from collections import namedtuple
Yard=namedtuple('Yard','name spans slopes ladders gap start goal stars item')
stages=[
 Yard('BACKYARD', [(0,19),(2,19),(0,17),(2,19)], (0,-1,1,0),
      [(9,'n',15,'n'),(4,'n',13,'b'),(7,'n',14,'n')], None,16,136,(102,122,27),(1,77)),
 Yard('TREEHOUSE',[(0,19),(0,17),(2,19),(0,17)], (0,1,-1,0),
      [(6,'h',11,'n'),(4,'n',14,'b'),(8,'n',16,'n')], None,144,24,(36,122,135),(2,84)),
 Yard('DRIVEWAY',[(0,19),(3,19),(0,17),(2,19)], (0,-1,1,0),
      [(6,'n',14,'e'),(5,'b',16,'n'),(4,'n',11,'h')], (1,10,2),16,136,(99,46,33),(0,60)),
 Yard('WINTER YARD',[(0,19),(0,17),(2,19),(0,17)], (0,1,-1,0),
      [(5,'n',13,'n'),(4,'n',9,'h'),(8,'b',15,'n')], (2,11,2),144,24,(57,104,146),(1,76)),
 Yard('PLAYGROUND',[(0,19),(1,19),(0,18),(1,19)], (0,0,0,0),
      [(5,'n',16,'d'),(8,'b',12,'n'),(3,'n',10,'h')],None,16,136,(143,35,107),(0,62)),
 Yard('FORT',[(0,19),(0,17),(2,19),(0,18)], (0,0,0,0),
      [(5,'n',11,'e'),(4,'e',15,'n'),(8,'n',13,'b')],(1,7,3),144,24,(26,99,137),(2,69)),
 Yard('ROOFTOPS',[(0,19),(2,19),(0,17),(1,19)], (0,-1,1,0),
      [(7,'n',16,'h'),(4,'b',14,'n'),(5,'n',10,'h')], (2,8,2),16,136,(126,34,26),(1,77)),
 Yard('GORILLA KINGDOM',[(0,19),(0,17),(2,19),(0,17)], (0,1,-1,0),
      [(4,'h',11,'n'),(6,'n',15,'b'),(9,'n',15,'n')],None,144,24,(63,107,133),(1,74)),
]

def floor(yard,f,x):
    return 128-32*f+yard.slopes[f]*((x//16)-5)

def links(yard):
    for f,(a,s,b,t) in enumerate(yard.ladders):
        yield f,a*8,s
        yield f,b*8,t
