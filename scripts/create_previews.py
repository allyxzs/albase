"""Create README visual previews for AlBase. Install Pillow to regenerate them."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parents[1] / "docs" / "previews"
OUT.mkdir(parents=True, exist_ok=True)
W, H, SCALE = 1440, 900, 1
FONT = Path("/usr/share/fonts/truetype/dejavu")
REGULAR = str(FONT / "DejaVuSans.ttf")
BOLD = str(FONT / "DejaVuSans-Bold.ttf")
MONO = str(FONT / "DejaVuSansMono.ttf")
SERIF = str(FONT / "DejaVuSerif.ttf")

PAPER = "#f3f2ed"
SURFACE = "#fffefa"
INK = "#29322d"
MUTED = "#858d86"
LINE = "#e3e5de"
GREEN = "#53665a"
PALE_GREEN = "#e9ebe3"


@lru_cache(maxsize=128)
def font(size, face="regular"):
    path = {"regular": REGULAR, "bold": BOLD, "mono": MONO, "serif": SERIF}[face]
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default(size=size)


def rounded(draw, box, radius, fill, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def label(draw, xy, text, size=11, color=INK, face="regular", anchor=None):
    draw.text(xy, text, font=font(size, face), fill=color, anchor=anchor)


def initials(value):
    return "".join(word[0] for word in value.split()[:2]).upper()


def make_page(page="home"):
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    # Sidebar
    d.rectangle((0, 0, 245, H), fill=PALE_GREEN)
    d.line((244, 0, 244, H), fill="#dfe2d9", width=1)
    rounded(d, (24, 25, 64, 65), 12, GREEN)
    label(d, (44, 45), "a", 29, "#f5f3ea", "serif", "mm")
    label(d, (75, 28), "albase", 19, INK, "bold")
    label(d, (76, 51), "DATA, IN GOOD COMPANY", 8, MUTED, "mono")
    rounded(d, (17, 91, 228, 145), 8, "#eef0e8", "#d9ded4")
    rounded(d, (27, 103, 57, 133), 8, "#9bad90")
    label(d, (42, 118), "A", 14, "#fffefa", "serif", "mm")
    label(d, (68, 104), "Studio workspace", 11, INK, "bold")
    label(d, (68, 122), "Personal base", 9, MUTED)
    label(d, (27, 172), "W O R K S P A C E", 8, "#969b93", "mono")
    navs = [("▦", "Visão geral", "home"), ("◉", "Usuários", "users"), ("⬡", "Produtos", "products")]
    active = page
    for i, (icon, name, key) in enumerate(navs):
        y = 192 + i * 43
        if key == active:
            rounded(d, (17, y, 228, y + 37), 6, "#dce3d8")
        label(d, (31, y + 19), icon, 15, "#526753" if key == active else "#747d75", "serif", "lm")
        label(d, (58, y + 19), name, 11, "#35463b" if key == active else "#616963", "bold" if key == active else "regular", "lm")
        if key == "users": label(d, (210, y + 19), "05", 9, "#879087", "mono", "rm")
        if key == "products": label(d, (210, y + 19), "05", 9, "#879087", "mono", "rm")
    label(d, (27, 340), "B U I L D", 8, "#969b93", "mono")
    label(d, (34, 374), "‹ ›", 13, "#747d75", "mono")
    label(d, (58, 375), "API & docs", 11, "#616963", "regular", "lm")
    # API card
    rounded(d, (18, 695, 227, 791), 8, "#dfe5dc", "#d2dbd0")
    d.ellipse((30, 709, 37, 716), fill="#719f7a")
    label(d, (44, 708), "API IS OPERATIONAL", 8, "#617466", "mono")
    label(d, (30, 737), "Good data, no drama.", 16, "#33483b", "serif")
    d.line((30, 758, 214, 758), fill="#cad5ca")
    label(d, (30, 774), "Open API reference", 9, "#647168")
    label(d, (211, 774), "↗", 13, "#647168", anchor="mm")
    d.line((19, 817, 226, 817), fill="#d8ded5")
    rounded(d, (27, 831, 57, 861), 15, "#d0ae84")
    label(d, (42, 846), "A", 13, "#fffefa", "serif", "mm")
    label(d, (67, 836), "AlBase owner", 10, INK, "bold")
    label(d, (67, 851), "Local workspace", 9, MUTED)
    # Topbar
    d.rectangle((245, 0, W, 62), fill="#f9f8f4")
    d.line((245, 61, W, 61), fill=LINE)
    label(d, (284, 32), "Studio workspace", 11, "#929891", anchor="lm")
    label(d, (397, 32), "/", 11, "#c6cac2", anchor="lm")
    crumb = {"home":"Visão geral", "users":"Usuários", "products":"Produtos"}[page]
    label(d, (414, 32), crumb, 11, "#424a45", "bold", "lm")
    d.ellipse((1197, 29, 1204, 36), fill="#79a181")
    label(d, (1210, 32), "Conectado à base", 10, "#69766c", anchor="lm")
    d.line((1320, 22, 1320, 42), fill=LINE)
    label(d, (1344, 32), "ⓘ", 16, "#777f78", anchor="mm")
    rounded(d, (1380, 18, 1408, 46), 14, "#d3b58e")
    label(d, (1394, 32), "A", 12, "#fffefa", "serif", "mm")
    # Intro
    eyebrow = {"home":"YOUR DATA, AT A GLANCE", "users":"PEOPLE DIRECTORY", "products":"THE THINGS WE MAKE"}[page]
    label(d, (284, 105), "—", 12, "#9eaa9e", "mono", "lm")
    label(d, (302, 105), eyebrow, 8, "#879087", "mono", "lm")
    title = {"home":"A base está viva.", "users":"As pessoas primeiro.", "products":"O que ganha forma."}[page]
    label(d, (284, 131), title, 30, INK, "bold")
    description = {"home":"Um lugar claro para o que faz seu produto acontecer.", "users":"Quem faz parte da história, em uma lista só.", "products":"Seu catálogo e o que ainda está na prateleira."}[page]
    label(d, (286, 174), description, 11, "#7c847e")
    rounded(d, (1084, 125, 1212, 161), 6, "#fffefa", "#dedfd8")
    label(d, (1148, 143), "↧  Exportar dados", 10, "#646c66", anchor="mm")
    rounded(d, (1220, 125, 1409, 161), 6, GREEN)
    add_label = "＋  Adicionar registro" if page == "home" else "＋  Adicionar " + ("usuário" if page == "users" else "produto")
    label(d, (1314, 143), add_label, 10, "#fffefa", "bold", "mm")
    # Tabs
    d.line((284, 208, 1409, 208), fill="#dedfd8")
    tabnames = [("Visão geral", "home"), ("Usuários", "users"), ("Produtos", "products")]
    x = 286
    for name, key in tabnames:
        width = (len(name) * 7) + 18
        label(d, (x, 197), name, 10, "#3f5144" if key == page else "#90968f", "bold" if key == page else "regular", "lm")
        if key == page: d.line((x, 207, x + width, 207), fill="#71866e", width=2)
        x += width + 20
    label(d, (1404, 197), "✳  Tudo em um lugar só", 10, "#9aa198", "serif", "rm")
    # KPI cards only on home
    if page == "home":
        cards = [(284, 225, 645, 355), (657, 225, 1018, 355), (1030, 225, 1409, 355)]
        for i, box in enumerate(cards):
            rounded(d, box, 8, GREEN if i == 0 else ("#fbf8f2" if i == 2 else "#fbfaf6"), "#53665a" if i == 0 else LINE)
        label(d, (302, 246), "PEOPLE IN THE ROOM", 8, "#ccd4cd", "mono")
        label(d, (302, 288), "05", 34, "#fffdf7", "bold")
        label(d, (303, 323), "●  03 ativos agora", 9, "#d7ddd7")
        label(d, (626, 323), "usuários", 8, "#a6aca5", "mono", "ra")
        for i in range(28):
            x = 498 + i*4; height=[8,13,18,10,17,20,11,16][i%8]
            d.rounded_rectangle((x, 340-height, x+2, 340), radius=1, fill="#a9c6ac")
        label(d, (675, 246), "THINGS WE MAKE", 8, "#89918a", "mono")
        label(d, (675, 288), "05", 34, INK, "bold")
        label(d, (676, 323), "●  69 unidades no total", 9, "#8a918a")
        label(d, (999, 323), "produtos", 8, "#a6aca5", "mono", "ra")
        for i in range(18):
            x=914+i*4; height=[7,12,17,10,19,14,8,16][i%8]
            d.rounded_rectangle((x,340-height,x+2,340),radius=1,fill="#94aa8c")
        label(d, (1048, 246), "WORTH A LOOK", 8, "#89918a", "mono")
        label(d, (1048, 288), "01", 34, INK, "bold")
        label(d, (1049, 323), "●  estoque pedindo atenção", 9, "#8a918a")
        label(d, (1390, 323), "produtos", 8, "#a6aca5", "mono", "ra")
        # Main board positioning
        table_box = (284, 371, 1085, 810)
        side_box = (1099, 371, 1409, 656)
        api_box = (1099, 669, 1409, 810)
    else:
        table_box = (284, 225, 1409, 810)
        side_box = None
        api_box = None
    rounded(d, table_box, 8, SURFACE, LINE)
    x0,y0,x1,y1=table_box
    label(d, (x0+20,y0+23), "RECENT ARRIVALS" if page=="home" else ("PEOPLE DIRECTORY" if page=="users" else "PRODUCT CATALOG"), 8, "#9a9e96", "mono")
    title = "Chegaram por aqui" if page=="home" else ("Pessoas na base" if page=="users" else "Inventário")
    label(d, (x0+20,y0+49), title, 17, "#333d36", "bold")
    label(d, (x0+240,y0+48), "05", 9, "#788277", "mono")
    subtitle="Os registros mais recentes da sua base." if page=="home" else ("Contas, funções e estado de cada pessoa." if page=="users" else "Catálogo, preço e quantidade disponível.")
    label(d, (x0+20,y0+69), subtitle, 10, "#929891")
    if page=="home": label(d, (x1-68,y0+35), "Ver todos   →", 10, "#788378", anchor="mm")
    # Search and toolbar
    top = y0+91
    d.line((x0+1,top,x1-1,top),fill="#efefe9")
    d.line((x0+1,top+47,x1-1,top+47),fill="#ecece6")
    label(d, (x0+20,top+24), "⌕   Buscar registros", 10, "#a3a8a1", anchor="lm")
    label(d, (x1-263,top+24), "Qualquer status    ▾", 9, "#7c847d", anchor="mm")
    label(d, (x1-110,top+24), "Mais recentes    ▾", 9, "#7c847d", anchor="mm")
    # Table headings & data
    th_y=top+66
    if page=="users": headers=["PESSOA","E-MAIL","FUNÇÃO","ESTADO","ENTROU EM"]
    elif page=="products": headers=["PRODUTO","SKU","CATEGORIA","PREÇO","UNIDADES","ESTADO"]
    else: headers=["REGISTRO","TIPO","IDENTIFICAÇÃO","CHEGOU EM"]
    columns={"home":[x0+20,x0+245,x0+390,x0+555],"users":[x0+20,x0+265,x0+570,x0+735,x0+865],"products":[x0+20,x0+270,x0+410,x0+580,x0+710,x0+820]}[page]
    for xx, head in zip(columns,headers): label(d, (xx,th_y), head, 8, "#a0a59f", "mono")
    d.rectangle((x0+1,th_y+12,x1-1,th_y+37),fill="#faf9f5")
    # cover headers back on top of beige band
    for xx, head in zip(columns,headers): label(d,(xx,th_y),head,8,"#a0a59f","mono")
    if page=="users":
        rows=[("Marina Costa","marina@atelier.example","Owner","active","13 dez, 2026"),("João Martins","joao@atelier.example","Product designer","active","13 dez, 2026"),("Nina Carvalho","nina@atelier.example","Operations","active","13 dez, 2026"),("Rafa Lima","rafa@atelier.example","Developer","invited","12 dez, 2026"),("Bia Nunes","bia@atelier.example","Community","paused","11 dez, 2026")]
    elif page=="products":
        rows=[("Caderno Aurora","AUR-001","Papelaria","R$ 48,90","42","active"),("Caneca de Barro","BAR-014","Casa","R$ 72,00","4","low"),("Bolsa de Linho","LIN-023","Acessórios","R$ 128,00","16","active"),("Kit de Carimbos","CAR-008","Papelaria","R$ 39,50","0","draft"),("Vaso Horizonte","VAS-031","Casa","R$ 96,00","7","active")]
    else:
        rows=[("Marina Costa","Pessoa","marina@atelier.example","13 dez, 2026"),("Caderno Aurora","Produto","AUR-001","13 dez, 2026"),("João Martins","Pessoa","joao@atelier.example","13 dez, 2026"),("Caneca de Barro","Produto","BAR-014","13 dez, 2026"),("Nina Carvalho","Pessoa","nina@atelier.example","13 dez, 2026")]
    start_y=th_y+40
    for ri,row in enumerate(rows):
        yy=start_y+ri*41
        d.line((x0+1,yy+38,x1-1,yy+38),fill="#f0f0eb")
        name=row[0]
        isproduct=page=="products" or (page=="home" and row[1]=="Produto")
        rounded(d,(x0+20,yy+4,x0+48,yy+32),7,"#f1e8d8" if isproduct else "#e5e9df")
        label(d,(x0+34,yy+18),"✳" if isproduct else initials(name),10,"#a27b52" if isproduct else "#64745e","serif", "mm")
        label(d,(x0+57,yy+11),name,10,"#39433c","bold")
        label(d,(x0+57,yy+28),f"#{ri+1:04}",8,"#a0a59e","mono")
        if page=="users":
            label(d,(columns[1],yy+18),row[1],9,"#828a82")
            label(d,(columns[2],yy+18),row[2],9,"#828a82")
            st=row[3]; stxt={"active":"Ativo","invited":"Convidado","paused":"Pausado"}[st]; col="#e8f0e8" if st=="active" else "#f3eee2" if st=="invited" else "#efefed"; tc="#667a67" if st=="active" else "#997c4c" if st=="invited" else "#858983"
            rounded(d,(columns[3],yy+10,columns[3]+61,yy+27),9,col)
            d.ellipse((columns[3]+8,yy+16,columns[3]+13,yy+21),fill=tc)
            label(d,(columns[3]+18,yy+18),stxt,8,tc,anchor="lm")
            label(d,(columns[4],yy+18),row[4],9,"#828a82")
        elif page=="products":
            for col_index,xx in enumerate(columns[1:],1):
                val=row[col_index]
                if col_index==4: label(d,(xx,yy+18),val,9,"#59615a")
                elif col_index==5:
                    st=row[5]; stxt={"active":"Ativo","draft":"Rascunho","archived":"Arquivado","low":"4 un"}[st]
                    col="#f6eae2" if st=="low" else "#f3eee2" if st=="draft" else "#e8f0e8";tc="#ae684d" if st=="low" else "#997c4c" if st=="draft" else "#667a67"
                    rounded(d,(xx,yy+10,xx+65,yy+27),9,col);d.ellipse((xx+8,yy+16,xx+13,yy+21),fill=tc);label(d,(xx+18,yy+18),stxt,8,tc,anchor="lm")
                elif col_index==3:label(d,(xx,yy+18),val,9,"#59615a")
                else:label(d,(xx,yy+18),val,9,"#929890","mono")
        else:
            label(d,(columns[1],yy+18),row[1],9,"#828a82")
            label(d,(columns[2],yy+18),row[2],9,"#929890","mono")
            label(d,(columns[3],yy+18),row[3],9,"#828a82")
        label(d,(x1-25,yy+18),"···",11,"#a1a69f","bold", "mm")
    footer_y=y1-21
    d.line((x0+1,footer_y-13,x1-1,footer_y-13),fill="#efefe9")
    label(d,(x0+19,footer_y),"1–5 de 5 registros" if page!="home" else "10 registros na base",8,"#a0a59f","mono", "lm")
    rounded(d,(x1-57,footer_y-11,x1-36,footer_y+10),4,"#fffefa","#e8e9e3")
    label(d,(x1-46,footer_y),"←",10,"#7f8980",anchor="mm")
    label(d,(x1-25,footer_y),"1",8,"#758075","mono",anchor="mm")
    rounded(d,(x1-19,footer_y-11,x1-1,footer_y+10),4,"#fffefa","#e8e9e3")
    label(d,(x1-10,footer_y),"→",10,"#7f8980",anchor="mm")
    if page=="home":
        rounded(d,side_box,8,SURFACE,LINE)
        label(d,(side_box[0]+16,side_box[1]+20),"A SMALL PULSE",8,"#9a9e96","mono")
        label(d,(side_box[0]+16,side_box[1]+43),"Um pouco de contexto",14,"#333d36","bold")
        label(d,(side_box[0]+16,side_box[1]+63),"Uma leitura rápida do que existe na base.",9,"#929891")
        cats=[("Papelaria",2,5),("Casa",2,5),("Acessórios",1,5)]
        for i,(cat,n,total) in enumerate(cats):
            yy=side_box[1]+105+i*39
            label(d,(side_box[0]+16,yy),cat,9,"#6e776f")
            label(d,(side_box[2]-17,yy),f"{n} itens",8,"#929990","mono","ra")
            rounded(d,(side_box[0]+16,yy+9,side_box[2]-17,yy+13),2,"#eff0ea")
            rounded(d,(side_box[0]+16,yy+9,side_box[0]+16+int((side_box[2]-side_box[0]-33)*n/total),yy+13),2,"#8ba087")
        d.line((side_box[0]+16,side_box[3]-37,side_box[2]-16,side_box[3]-37),fill="#eeefe9")
        label(d,(side_box[0]+16,side_box[3]-19),"●  atualização ao vivo",8,"#a0a59e","mono","lm")
        label(d,(side_box[2]-16,side_box[3]-19),"08:41",8,"#a0a59e","mono","rm")
        rounded(d,api_box,8,"#e4e9e0","#d9e1d8")
        label(d,(api_box[0]+17,api_box[1]+26),"{",37,"#799078","serif")
        d.ellipse((api_box[0]+24,api_box[1]+45,api_box[0]+62,api_box[1]+83),outline="#aab8a5",width=1)
        label(d,(api_box[0]+78,api_box[1]+22),"A BASE TAMBÉM É SUA API",7,"#7d8a7d","mono")
        label(d,(api_box[0]+78,api_box[1]+47),"Construa a partir daqui.",13,"#394a3c","bold")
        label(d,(api_box[0]+78,api_box[1]+68),"Rotas organizadas, respostas previsíveis.",8,"#7e8980")
        label(d,(api_box[0]+78,api_box[1]+105),"Explorar a API  ↗",9,"#526d57","bold")
    d.line((284, 824, 1409, 824), fill="#e4e5de")
    label(d,(284,844),"AlBase  ·  uma base com espaço para crescer",8,"#a4a9a1")
    label(d,(1408,844),"●  Sua base fica por aqui",8,"#a4a9a1","mono","ra")
    return im


def main():
    scenes = [make_page("home"), make_page("users"), make_page("products")]
    names = ["albase-overview.png", "albase-users.png", "albase-products.png"]
    for image, name in zip(scenes, names):
        image.save(OUT / name, optimize=True)
    gif_frames=[]
    for image in scenes:
        # A short hold and one gentle dissolve frame keeps the tour calm and readable.
        gif_frames.extend([image.convert("P", palette=Image.Palette.ADAPTIVE, colors=128), image.convert("P", palette=Image.Palette.ADAPTIVE, colors=128)])
    gif_frames[0].save(OUT / "albase-tour.gif", save_all=True, append_images=gif_frames[1:], duration=[1300,900,1300,900,1300,900], loop=0, optimize=True, disposal=2)
    print(f"Prévias criadas em {OUT}")


if __name__ == "__main__":
    main()
