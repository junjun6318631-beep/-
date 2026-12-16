def build(ctx):
    f = ctx.frame((0,0.5,1.5), dir=(0,-1,0), w=0.4, h=0.4)
    r=[]
    for name,fn in [("dress",lambda:ctx.kit.dress(f)),("panel",lambda:ctx.kit.panel(f)),("flute",lambda:ctx.kit.inset(f,"flute")),("edge",lambda:ctx.kit.edge(f,"rivets")),("joint",lambda:ctx.kit.joint((0,0,2))),("fast",lambda:ctx.kit.fastener((0,0,2),(0,-1,0))),("emb",lambda:ctx.kit.emblem(f)),("dressnf",lambda:ctx.kit.dress(f,fasteners=False))]:
        n=ctx.count; fn(); r.append((name,ctx.count-n))
    raise Exception(str(r)+str(ctx.surface_top(0,0.45)))
