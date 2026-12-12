"""Render original small-scale sculptures as WebP cards. No external meshes, textures or fonts."""
from math import pi, sin, cos, radians, sqrt

import numpy as np
from numba import njit, prange
from PIL import Image
from scipy.ndimage import gaussian_filter

# Pigment, metallic response, gloss and emission. All scene coordinates are in studio units.
MATERIALS = {
    'brass': ('dda054', .95, .72, 0), 'bronze': ('914027', .94, .74, 0),
    'gold': ('ffc867', .97, .89, 0), 'silver': ('b3c4c6', .9, .86, 0),
    'ink': ('152435', .7, .78, 0), 'carbon': ('20292b', .4, .7, 0),
    'cream': ('f2dbb3', .04, .42, 0), 'bone': ('e6ebe4', .05, .34, 0),
    'jade': ('139583', .58, .85, 0), 'lapis': ('21499b', .63, .76, 0),
    'coral': ('e1502c', .37, .63, 0), 'red': ('9e2338', .48, .72, 0),
    'violet': ('7858a9', .49, .8, 0), 'ice': ('7bceeb', .34, .79, 0),
    'olive': ('798647', .42, .57, 0), 'rust': ('b9552c', .24, .23, 0),
    'ember': ('ff902f', .3, .69, 1.2), 'mint': ('37f6cd', .23, .7, .92),
    'star': ('b3edff', .1, .72, 1.1), 'rose': ('ff809d', .31, .77, .8),
}
PALETTE = np.array([[*(int(h[i:i+2],16)/255 for i in (0,2,4)), m, g, b]
                    for h, m, g, b in MATERIALS.values()])
X, Y, Z = np.eye(3)
O = np.zeros(3)
TAU = 2*pi


def unit(v):
    return v / np.linalg.norm(v, axis=-1, keepdims=True).clip(min=1e-9)


def basis(n):
    n = unit(np.asarray(n))
    u = unit(np.cross(Y if abs(n[1]) < .9 else Z, n))
    return np.array([u, np.cross(n,u), n])


def rotation(a=0, b=0, c=0):
    """Local x, y, z angles in degrees."""
    x, y, z = map(radians, (a,b,c))
    return np.array([[cos(z),-sin(z),0],[sin(z),cos(z),0],[0,0,1]]) @ np.array(
        [[cos(y),0,sin(y)],[0,1,0],[-sin(y),0,cos(y)]]) @ np.array(
        [[1,0,0],[0,cos(x),-sin(x)],[0,sin(x),cos(x)]])


class Studio:
    def __init__(self, bearing=25, elevation=27, cast='jade'):
        self.camera = rotation(90-elevation,0,bearing)
        self.cast = cast
        self.mesh = []

    def surface(self, xyz, normal, mat):
        vertices = np.concatenate([xyz, normal], axis=-1)
        a, b = vertices[:-1,:-1], vertices[1:,:-1]
        c, d = vertices[1:,1:], vertices[:-1,1:]
        self.mesh.append((np.stack([a,b,c,a,c,d], axis=-2).reshape(-1,3,6),
                          list(MATERIALS).index(mat)))

    def bead(self, p, r, mat='brass', segments=32):
        a,b = np.meshgrid(np.linspace(0,TAU,segments+1),np.linspace(-pi/2,pi/2,segments//2+1))
        n = np.stack((np.cos(a)*np.cos(b),np.sin(a)*np.cos(b),np.sin(b)),axis=-1)
        self.surface(p + r*n,n,mat)

    def tube(self, points, radius=.04, mat='brass', segments=12, normal=None):
        p = np.asarray(points)
        tangent = unit(np.gradient(p,axis=0))
        ref = normal if normal is not None else basis(tangent[0])[0]
        x = unit(np.cross(tangent,ref))
        y = np.cross(tangent,x)
        a = np.linspace(0,TAU,segments+1)[None,:,None]
        n = x[:,None,:]*np.cos(a) + y[:,None,:]*np.sin(a)
        self.surface(p[:,None,:]+radius*n,n,mat)

    def hoop(self, p, r, tube=.05, mat='brass', axis=Z, arc=(0,360)):
        u,v,w = basis(axis)
        a = np.linspace(*np.radians(arc),100)[:,None]
        self.tube(p + r*(u*np.cos(a)+v*np.sin(a)),tube,mat,18,w)

    def drum(self, p, r, h, mat='brass', axis=Z, hole=0, segments=64):
        """Turned part with filleted lips, optionally bored through."""
        f = min(.035, h*.21, (r-hole)*.2)
        u,v,w = basis(axis)
        profile = [(hole,h/2,0,1), (r-f,h/2,0,1), (r,h/2-f,1,0),
                   (r,-h/2+f,1,0), (r-f,-h/2,0,-1), (hole,-h/2,0,-1)]
        if hole > 0:
            profile.extend([(hole,-h/2,-1,0),(hole,h/2,-1,0)])
        a = np.linspace(0, TAU, segments+1)[None,:,None]
        radial = u*np.cos(a)+v*np.sin(a)
        rho,z,nr,nz = np.asarray(profile).T[:,:,None,None]
        self.surface(p + rho*radial+z*w, nr*radial+nz*w, mat)

    def rod(self, p, q, radius=.042, mat='brass'):
        p,q = np.asarray(p),np.asarray(q)
        self.drum((p+q)*.5,radius,np.linalg.norm(q-p),mat,q-p,segments=16)

    def block(self, p, sizes, mat='ink', angles=(0,0,0), edge=.06):
        half = np.asarray(sizes)*.5
        r = min(edge, min(half)*.85)
        rot = rotation(*angles)
        for k in range(3):
            i,j = (k+1)%3,(k+2)%3
            samples = [np.r_[np.linspace(-h,-h+r,4), np.linspace(h-r,h,4)] for h in half]
            a,b = np.meshgrid(samples[i],samples[j])
            for s in (-1,1):
                xyz = np.empty((*a.shape,3))
                xyz[...,i], xyz[...,j], xyz[...,k] = a,b,s*half[k]
                core = xyz.clip(-half+r,half-r)
                n = unit(xyz-core)
                self.surface(p + (core+r*n)@rot.T, n@rot.T, mat)

    def render(self, width=1440):
        height = width*2//3
        faces = np.concatenate([f for f,_ in self.mesh])
        colors = np.concatenate([np.full(len(f),m,dtype=np.int32) for f,m in self.mesh])
        faces[:,:,:3] = faces[:,:,:3] @ self.camera
        faces[:,:,3:] = faces[:,:,3:] @ self.camera
        lo,hi = faces[:,:,:3].min(axis=(0,1)), faces[:,:,:3].max(axis=(0,1))
        scale = min(width*.81/(hi[0]-lo[0]),height*.79/(hi[1]-lo[1]))
        faces[:,:,:3] -= (lo+hi)/2
        faces[:,:,:3] *= [scale,-scale,scale]
        faces[:,:,:2] += [width/2,height*.49]
        depth = np.full((height,width),-1e5,np.float32)
        normals = np.empty((height,width,3),np.float32)
        materials = np.zeros((height,width),np.int32)
        raster(faces,colors,depth,normals,materials)
        cast = PALETTE[list(MATERIALS).index(self.cast),:3]
        rgb = illuminate(depth,normals,materials,PALETTE,cast,scale)
        for channel in range(3):
            rgb[:,:,channel] += .34*gaussian_filter((rgb[:,:,channel]-1.).clip(min=0),width*.009)
        rgb = rgb / (1 + rgb**3)**(1/3)
        noise = np.random.default_rng(len(faces)).normal(size=(height,width,1))
        image = np.clip(rgb*255+noise*2.6,0,255).astype('uint8')
        return Image.fromarray(image)


@njit(cache=True)
def raster(faces,colors,depth,normals,materials):
    height,width = depth.shape
    for index in range(len(faces)):
        a,b,c = faces[index]
        x0,y0 = a[0],a[1]
        bx,by = b[0]-x0,b[1]-y0
        cx,cy = c[0]-x0,c[1]-y0
        det = bx*cy-by*cx
        if abs(det) < 1e-8:
            continue
        for y in range(max(0,int(min(y0,b[1],c[1]))),min(height,int(max(y0,b[1],c[1]))+1)):
            for x in range(max(0,int(min(x0,b[0],c[0]))),min(width,int(max(x0,b[0],c[0]))+1)):
                u = ((x-x0)*cy-(y-y0)*cx)/det
                v = ((y-y0)*bx-(x-x0)*by)/det
                if u < 0 or v < 0 or u+v > 1:
                    continue
                z = a[2]*(1-u-v)+b[2]*u+c[2]*v
                if z <= depth[y,x]:
                    continue
                depth[y,x] = z
                materials[y,x] = colors[index]
                for j in range(3):
                    normals[y,x,j] = a[3+j]*(1-u-v)+b[3+j]*u+c[3+j]*v


@njit(cache=True, parallel=True)
def illuminate(depth,normals,materials,colors,cast,scale):
    h,w = depth.shape
    rgb = np.empty((h,w,3),np.float32)
    for y in prange(h):
        for x in range(w):
            sx,sy = (x-w*.5)/w,(h*.5-y)/h
            z = depth[y,x]
            if z < -1e4:
                halo = np.exp(-5*((sx+.18)**2+(sy-.15)**2))
                warm = np.exp(-18*((sx-.25)**2+(sy+.22)**2))
                for ch in range(3):
                    rgb[y,x,ch] = (.018+.018*ch)+halo*(.045+.155*cast[ch])+warm*(.091-.029*ch)
                continue
            nx,ny,nz = normals[y,x]
            norm = sqrt(nx*nx+ny*ny+nz*nz)
            if norm == 0: norm=1
            nx,ny,nz = nx/norm,ny/norm,abs(nz/norm)
            mat=colors[materials[y,x]]
            metal,gloss,emission=mat[3],mat[4],mat[5]
            rx,ry,rz = 2*nx*nz,2*ny*nz,2*nz*nz-1
            ao=0.
            for k in range(18):
                dist = 2+scale*(.008+.5*(k/18)**2)
                dx,dy = int(cos(k*2.4)*dist),int(sin(k*2.4)*dist)
                if 0<=x+dx<w and 0<=y+dy<h:
                    dz = depth[y+dy,x+dx]-z
                    if abs(dz)<scale*1.1:
                        ao += max(0,(dx*nx-dy*ny+dz*nz)/sqrt(dist*dist+dz*dz)-.07)
            ambient = max(.22,1-ao*.119)
            key = max(0,-.54*nx+.74*ny+.4*nz)
            fill = max(0,.84*nx+.32*ny+.43*nz)
            rim = max(0,.72*nx+.58*ny-.38*nz)
            edge = (1-nz)**3
            # Long softboxes in reflected view coordinates, with narrow hot edges.
            left = max(0,-.82*rx+.46*ry+.33*rz)
            right = max(0,.9*rx+.12*ry-.39*rz)
            overhead = max(0,.97*ry+.24*rz)
            band = max(0,1-abs(rx+.69+.12*ry)*4.7)**2
            strip = max(0,1-abs(ry+.47)*13)**2
            light = left**(6+gloss*44)*1.4+overhead**15*.71+band*.7
            back = right**14*1.75 + rim**4 + edge*.63
            for ch in range(3):
                tint = mat[ch]
                warm,cool = 1.03-.094*ch,.59+.21*ch
                diffuse = tint*(.19+key*warm*.8+fill*cool*.43)
                spec = (tint*metal+1-metal)*(.22+gloss*.8)
                refl = light*warm+back*cool+strip*(.09+metal*.45)
                metal_shade = 1+metal*(.39*ry+.25*rz-.15)
                rgb[y,x,ch] = max(0.,(diffuse*metal_shade+spec*refl)*ambient+tint*emission)
    return rgb
