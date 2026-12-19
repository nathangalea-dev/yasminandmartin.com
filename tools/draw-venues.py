"""Build the two venue line drawings from points traced over the reference photos."""
import pathlib, sys

OUT = pathlib.Path(sys.argv[1])
HEAD = ('<svg viewBox="0 0 400 300" aria-hidden="true" fill="none" stroke="#e4cab1" stroke-width="2" '
        'stroke-linecap="round" stroke-linejoin="round" '
        'style="display:block;width:min(260px,78%);height:auto;margin:0 auto 14px;overflow:visible">')
THIN = ' stroke-width="1.2" opacity=".75"'


def maker(scale, dx, dy):
    def pt(x, y):
        return '%.1f %.1f' % (x * scale + dx, y * scale + dy)

    def line(*pts, close=False):
        return 'M' + 'L'.join(pt(x, y) for x, y in pts) + ('Z' if close else '')

    def arch(x1, y1, x2, y2, top):
        """Round arch from one springing point to the other, rising to height `top`."""
        rx = abs(x2 - x1) / 2 * scale
        ry = (min(y1, y2) - top) * scale
        return 'M%s A%.1f %.1f 0 0 1 %s' % (pt(x1, y1), rx, ry, pt(x2, y2))

    def urn(cx, y):
        x, yy = cx * scale + dx, y * scale + dy
        return ('M%.1f %.1f h7 M%.1f %.1f c-4 -4 -3 -9 2.5 -10 c5.5 1 6.5 6 2.5 10 M%.1f %.1f v-3'
                % (x - 3.5, yy, x - 2.5, yy, x, yy - 10))

    return pt, line, arch, urn


def path(d, extra=''):
    return '<path d="%s"%s></path>' % (d, extra)


# ---------------------------------------------------------------- chapel
pt, L, A, U = maker(0.3157, 0, 0)
main, thin = [], []

# nave: long side wall and its cornice
main += [L((92, 350), (350, 287), (432, 284), (835, 176)),
         L((98, 364), (350, 301), (432, 298), (835, 192)),
         L((92, 350), (86, 505)), L((430, 298), (430, 470)), L((350, 301), (350, 470)),
         L((835, 176), (835, 338))]
# set-back roof level behind the bell-cot
main += [L((222, 318), (222, 262), (345, 232))]
# bell-cot
main += [L((345, 287), (345, 135), (460, 152), (460, 278)),
         L((335, 135), (402, 100), (470, 152)),
         A(385, 240, 418, 244, 190), L((385, 240), (385, 262)), L((418, 244), (418, 266))]
main += ['M%s m-3.5 0 a3.5 3.5 0 1 0 7 0 a3.5 3.5 0 1 0 -7 0' % pt(403, 86),
         L((428, 96), (428, 122)), L((420, 104), (436, 104))]
# windows on the side wall
thin += [L((478, 357), (530, 347), (530, 455), (478, 463), close=True),
         L((665, 312), (725, 301), (725, 372), (665, 381), close=True),
         L((185, 379), (228, 372), (228, 480), (185, 487), close=True)]
# lower side building and buttress
main += [L((86, 505), (60, 742)), L((215, 497), (500, 463)), L((215, 497), (205, 735)),
         L((75, 532), (18, 718))]
# gable over the front, with its finials
main += [L((808, 168), (808, 126), (838, 121), (838, 160)),
         'M%s m-4.5 0 a4.5 4.5 0 1 0 9 0 a4.5 4.5 0 1 0 -9 0' % pt(822, 98),
         L((850, 152), (908, 112), (958, 158), (940, 232)),
         L((835, 182), (1022, 296)), L((955, 215), (1000, 212), (1022, 296))]

# portico: cornice, frieze and the corner
main += [L((510, 402), (1032, 312), (1182, 374), (1262, 462)),
         L((514, 418), (1032, 329), (1180, 390)),
         L((510, 402), (510, 470)), L((1036, 329), (1040, 600)),
         L((565, 420), (565, 640)), L((565, 500), (930, 456))]
thin += [L((565, 472), (930, 430)), L((738, 400), (738, 520))]
# statue on the left corner
thin += ['M%s m-3 0 a3 3 0 1 0 6 0 a3 3 0 1 0 -6 0' % pt(545, 452),
         L((532, 552), (534, 480), (545, 466), (556, 480), (558, 552))]
# the two arches on the near side
main += [A(582, 600, 722, 598, 518), A(750, 592, 930, 586, 488)]
thin += [A(596, 600, 708, 598, 536), A(766, 592, 914, 586, 506)]
main += [L((582, 600), (582, 770)), L((722, 598), (722, 782)), L((760, 596), (760, 782)),
         L((716, 600), (766, 597)), L((930, 586), (930, 782)), L((930, 600), (1040, 598)),
         L((1040, 600), (1040, 782)), L((1075, 612), (1075, 782))]
# niche with its figure, and the one round the corner
main += ['M%s L%s A%.1f %.1f 0 0 1 %s L%s Z' % (pt(950, 508), pt(950, 402), 27.5 * .3157, 30 * .3157,
                                               pt(1005, 402), pt(1005, 508))]
thin += ['M%s m-3 0 a3 3 0 1 0 6 0 a3 3 0 1 0 -6 0' % pt(978, 424),
         L((964, 505), (966, 450), (978, 438), (990, 450), (992, 505)),
         'M%s L%s A%.1f %.1f 0 0 1 %s L%s' % (pt(1066, 520), pt(1066, 412), 11 * .3157, 22 * .3157,
                                             pt(1088, 416), pt(1088, 524))]
# the three arches of the front, seen from the side
main += [A(1112, 592, 1152, 588, 530), A(1166, 602, 1208, 600, 545), A(1220, 612, 1256, 614, 572),
         L((1112, 592), (1112, 782)), L((1152, 588), (1152, 782)), L((1166, 602), (1166, 782)),
         L((1208, 600), (1208, 782)), L((1220, 612), (1220, 782)), L((1256, 614), (1256, 782))]
# doors and window in the back wall
thin += [L((670, 815), (670, 680), (720, 680), (720, 815)), L((595, 775), (595, 672), (628, 672), (628, 775)),
         L((878, 697), (900, 697), (900, 765), (878, 765), close=True)]

# balustrade, pedestals and urns
main += [L((752, 862), (752, 784), (1267, 784)), L((752, 862), (1267, 864)),
         L((552, 850), (552, 780), (660, 780), (660, 850)), L((462, 842), (462, 774), (510, 774), (510, 842))]
bal = path(L((790, 823), (1240, 824)), ' stroke-width="15" stroke-dasharray="1.4 5" stroke-linecap="butt" opacity=".75"')
main += [U(487, 772), U(575, 778), U(637, 778), U(778, 782), U(970, 782), U(1213, 782)]
# steps
main += [L((440, 852), (1267, 874))]
thin += [L((405, 868), (1267, 895)), L((352, 886), (1267, 918)), L((300, 902), (1267, 942))]
# rubble wall and gateway on the left, ground
main += [L((0, 762), (250, 737), (262, 712), (440, 702), (440, 852)), L((0, 900), (300, 902)),
         L((335, 866), (335, 742), (385, 740), (385, 862))]
thin += [L((0, 800), (250, 780)), L((0, 845), (255, 830)), L((60, 765), (62, 800)), L((150, 750), (152, 785)),
         L((100, 800), (102, 842)), L((200, 785), (202, 828))]

chapel = HEAD + ''.join(path(d) for d in main) + '<g%s>' % THIN + ''.join(path(d) for d in thin) + '</g>' + bal + '</svg>\n'
(OUT / 'chapel.svg').write_text(chapel)

# ---------------------------------------------------------------- palazzo
pt, L, A, U = maker(0.74, 20, -52)
main, thin = [], []
# house and turret
main += [L((105, 235), (105, 143), (392, 143), (392, 235)), L((127, 143), (127, 112), (167, 112), (167, 143)),
         L((124, 112), (170, 112))]
thin += [L((105, 152), (392, 152)), L((143, 121), (151, 121), (151, 130), (143, 130), close=True),
         L((133, 160), (133, 218)), L((363, 160), (363, 218)), L((129, 160), (137, 160)), L((359, 160), (367, 160)),
         L((105, 222), (182, 222)), L((312, 222), (392, 222))]
main += [L((175, 190), (194, 190), (194, 215), (175, 215), close=True),
         L((238, 190), (262, 190), (262, 215), (238, 215), close=True),
         L((303, 190), (322, 190), (322, 215), (303, 215), close=True)]
# canopy roofs either side of the great arch
main += [L((182, 258), (112, 258), (120, 236), (188, 236)), L((312, 258), (386, 258), (380, 236), (306, 236)),
         L((112, 258), (112, 272), (182, 272)), L((386, 258), (386, 272), (312, 272))]
thin += [L((135, 238), (130, 257)), L((152, 238), (149, 257)), L((169, 238), (167, 257)),
         L((362, 238), (367, 257)), L((345, 238), (348, 257)), L((328, 238), (330, 257))]
main += [A(180, 272, 314, 272, 214), A(194, 272, 300, 272, 230), L((180, 272), (314, 272))]
thin += [L((247, 232), (247, 272)), L((222, 238), (228, 272)), L((272, 238), (266, 272))]
# ground floor
main += [L((116, 272), (116, 330)), L((382, 272), (382, 330)), L((194, 272), (194, 330)), L((300, 272), (300, 330)),
         L((226, 272), (226, 330)), L((268, 272), (268, 330)), L((237, 330), (237, 286), (258, 286), (258, 330))]
thin += [L((132, 282), (184, 282), (184, 330), (132, 330), close=True), L((158, 282), (158, 330)),
         L((310, 282), (366, 282), (366, 330), (310, 330), close=True), L((338, 282), (338, 330))]
# potted palms by the door
for cx in (207, 289):
    main.append('M%s l2 -8 h8 l2 8' % pt(cx - 7, 330))
    main.append('M%s c-6 -7 -10 -9 -14 -8 M%s c-2 -9 -2 -12 0 -15 M%s c5 -8 9 -10 13 -9'
                % (pt(cx, 320), pt(cx, 320), pt(cx, 320)))
# ground, lawn and the long path
main += [L((0, 340), (222, 340)), L((270, 340), (485, 340)),
         L((222, 340), (150, 470)), L((270, 340), (353, 470))]
thin += [L((228, 340), (162, 470)), L((264, 340), (341, 470)),
         L((212, 362), (282, 362)), L((198, 390), (300, 390)), L((180, 425), (322, 425)),
         L((246, 362), (244, 390)), L((236, 390), (228, 425)), L((262, 390), (272, 425)), L((250, 425), (252, 470))]
# trees: a large one on the left, shrubs and a palm on the right
x0, y0 = 0, -66
def T(d):  # hand-drawn curves written straight in drawing units
    return d
trees = ('<path transform="translate(0 -14) scale(.78 1)" d="M4 214 C-8 180 2 150 22 138 C18 108 44 86 66 96 C86 82 110 100 104 124 '
         'C120 140 116 168 98 176 C104 196 90 212 72 210 M52 214 V182 M52 190 C44 180 38 176 30 174 M52 182 C60 172 66 168 74 166"></path>'
         '<path transform="translate(74 -14) scale(.8 1)" d="M396 214 C410 196 400 176 384 172 C388 150 372 134 354 142 C346 120 322 124 322 146 '
         'C308 152 306 174 320 182 C312 196 322 212 336 212 M346 214 C348 190 346 172 342 158 M342 158 C332 148 320 148 312 156 '
         'M342 158 C338 144 326 138 316 140 M342 158 C344 144 354 136 364 138 M342 158 C352 150 364 152 370 160 '
         'M342 158 C350 160 356 168 356 178 M342 158 C334 162 330 170 330 180"></path>')
thin += []

palazzo = HEAD + trees + ''.join(path(d) for d in main) + '<g%s>' % THIN + ''.join(path(d) for d in thin) + '</g></svg>\n'
(OUT / 'palazzo.svg').write_text(palazzo)

page = ('<!DOCTYPE html><meta charset="utf-8"><title>sketches</title><body style="margin:0;background:#3c1b22;'
        'display:flex;gap:40px;justify-content:center;align-items:center;min-height:100vh">'
        + chapel.replace('width:min(260px,78%)', 'width:620px').replace('margin:0 auto 14px', 'margin:0')
        + palazzo.replace('width:min(260px,78%)', 'width:620px').replace('margin:0 auto 14px', 'margin:0')
        + '</body>')
(OUT / 'sketch-check.html').write_text(page)
print('ok')
