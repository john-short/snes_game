import sys; sys.path.insert(0,'/home/user/review'); sys.path.insert(0,'/home/user/snes_game/tools')
import mapc, rendermap
mud={'mud','mud2','mud3','mud_debris','mud_fish','puddle','anchor','rowboat','pier_post','boat_00','boat_01','boat_02','boat_10','boat_11','boat_12'}
cl={'cliff','bush','rock','stone_marker','lamppost'}|{f'lh_{a}{b}' for a in range(7) for b in range(2)}
mapc.JOINS['mud']=mud|{'pier'}
mapc.JOINS['cliff']=cl
rendermap.render('/home/user/snes_game/assets/maps/brindle.map','/home/user/review/mock/brindle_joins.png')
