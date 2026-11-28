# 2D floor geometry. v1: every footprint is an axis-aligned rectangle (rotations 0/90/180/270).
#
# TODO(milestone 1): rectangle type: overlap (with optional gap), fully-inside, grow/shrink.
# TODO(milestone 2): floor occupancy grid with obstacles grown by half the walkway width.
# TODO(milestone 2): BFS reachability on that grid (used by the walkway rule).


class Rect():
    """A rectangle class where corners are (x0, y0) bottom-left and (x1, y1) top-right.
    Touching edges do NOT count as overlapping; flush edges DO count as inside.
    Input = x0 : float, y0 : float, x1 : float, y1 : float
    Ensure x0 <= x1 and y0 <= y1
    """
    def __init__(self, x0, y0, x1, y1):
        if x0 > x1 or y0 > y1:
            raise ValueError(f"Bad Rect: ({x0}, {y0}) to ({x1}, {y1})")
        self.x0 = x0
        self.y0 = y0
        self.x1 = x1
        self.y1 = y1
    def __repr__(self):
        
        return f"Rect(x0 = {self.x0}, y0 = {self.y0}, x1 = {self.x1}, y1 = {self.y1})"

    def __eq__(self, other):
        if not isinstance(other, Rect):
            return NotImplemented
        if self.x0 == other.x0 and self.x1 == other.x1 and self.y0 == other.y0 and self.y1 == other.y1:
            return True 
        else:
            return False
    """
    Returns the width in (m) [x1 - x0]
    """
    def getWidth(self):
        return (self.x1 - self.x0)

    """
    Returns the legnth in (m) y1 - y0
    """
    def getDepth(self):
        return (self.y1 - self.y0)

    def getArea(self):
        return (self.getWidth() * self.getDepth())

    def overlaps(self, other, gap = 0.0):
        EPS = 1e-6
        #is this to the right of other
        if other.x0 + EPS >= self.x1+gap:
            return False
        elif other.x1 + gap <= self.x0 + EPS: 
            return False
        elif other.y0 + EPS >= self.y1 + gap:
            return False
        elif other.y1+gap <= self.y0 + EPS:
            return False
        else:
            return True

    def grow(self, m):
        return Rect(self.x0 - m, self.y0 - m, self.x1 + m, self.y1 + m)

    def inside(self, other):
        EPS = 1e-6
        if (other.x0 <= self.x0+EPS and self.x0 <= other.x1+EPS) and (other.x0 <= self.x1+EPS and self.x1 <= other.x1+EPS) and (other.y0 <= self.y0+EPS and self.y0 <= other.y1+EPS) and (other.y0 <= self.y1+EPS and self.y1 <= other.y1+EPS):
            return True
        else:
            return False
        
    def copy(self):
        return Rect(self.x0, self.y0, self.x1, self.y1)


class Box:
    def __init__(self, x0, y0, z0, x1, y1, z1):
        if x0 > x1 or y0 > y1 or z0 > z1:
            raise ValueError(f"Bad Box: ({x0}, {y0}, {z0}) to ({x1}, {y1}, {z1})")
        self.x0 = x0
        self.y0 = y0
        self.z0 = z0
        self.x1 = x1
        self.y1 = y1
        self.z1 = z1

    def __repr__(self):   
            return f"Box(x0 = {self.x0}, y0 = {self.y0}, z0 = {self.z0} x1 = {self.x1}, y1 = {self.y1}, z1 = {self.z1})"
    
    def __eq__(self, other):
        if not isinstance(other, Box):
            return NotImplemented
        if self.x0 == other.x0 and self.x1 == other.x1 and self.y0 == other.y0 and self.y1 == other.y1 and self.z1 == other.z1 and self.z0 == other.z0:
            return True 
        else:
            return False

    def getWidth(self):
        return (self.x1 - self.x0)

    def getDepth(self):
        return (self.y1 - self.y0)

    def getHeight(self):
        return (self.z1 - self.z0)

    def getVolume(self):
        return (self.getWidth() * self.getHeight() * self.getDepth())

    def grow(self, m):
        return Box(self.x0 - m, self.y0 - m, self.z0 - m, self.x1 + m, self.y1 + m, self.z1 + m)
    def inside(self, other):
        EPS = 1e-6
        if (other.x0 <= self.x0+EPS and self.x0 <= other.x1+EPS) and (other.x0 <= self.x1+EPS and self.x1 <= other.x1+EPS) and (other.y0 <= self.y0+EPS and self.y0 <= other.y1+EPS) and (other.y0 <= self.y1+EPS and self.y1 <= other.y1+EPS) and (other.z0 <= self.z0+EPS and self.z0 <= other.z1+EPS) and (other.z0 <= self.z1 +EPS and self.z1 <= other.z1+EPS):
            return True
        else:
            return False
    def overlaps(self, other, gap = 0.0):
        EPS = 1e-6
        #is this to the right of other
        if other.x0 + EPS >= self.x1+gap:
            return False
        elif other.x1 + gap <= self.x0 + EPS: 
            return False
        elif other.y0 + EPS >= self.y1 + gap:
            return False
        elif other.y1+gap <= self.y0 + EPS:
            return False
        elif other.z0 +EPS >= self.z1+gap:
            return False
        elif other.z1 + gap <= self.z0 + EPS:
            return False
        else:
            return True

    def footprint(self):
        return Rect(self.x0, self.y0, self.x1, self.y1)

    def copy(self):
        return Box(self.x0, self.y0, self.z0, self.x1, self.y1, self.z1)


class Polygon:
    """A flat shape in 3D: corners in order, the last one connects back to the first.
    Input = corners : list of (x, y) or (x, y, z), 2D corners get z = 0
    """
    def __init__(self, corners):
        self.corners = [(c[0], c[1], c[2] if len(c) > 2 else 0.0) for c in corners]

    def __repr__(self):
        return f"Polygon({self.corners})"

    def __eq__(self, other):
        return isinstance(other, Polygon) and self.corners == other.corners

    def __len__(self):
        return len(self.corners)

    def footprint(self):
        """The shape seen from straight above (z dropped), same idea as Box.footprint."""
        return Polygon([(c[0], c[1]) for c in self.corners])

    def clip_plane(self, point, normal):
        """The part on the side of a plane that normal points to, as a new Polygon.
        The plane goes through point. Corners exactly on the plane are kept."""
        #how far a corner is past the plane, measured along normal: s = (p - point) . normal
        #s >= 0 means keep it, s < 0 means cut it off
        def side(p):
            return sum((p[k] - point[k]) * normal[k] for k in range(3))

        #where the edge p -> q crosses the plane: t = s(p) / (s(p) - s(q)), then p + t * (q - p)
        def crossing(p, q):
            t = side(p) / (side(p) - side(q))
            return tuple(p[k] + t * (q[k] - p[k]) for k in range(3))

        out = []
        for i in range(len(self.corners)):
            p = self.corners[i - 1]   #previous corner (when i = 0, i - 1 = -1 wraps to the last one)
            q = self.corners[i]
            #p and q on opposite sides: the edge crosses t  he plane, add the crossing point
            if side(p) * side(q) < 0:
                out.append(crossing(p, q))
            #q on the kept side (or right on the plane): keep it
            if side(q) >= 0:
                out.append(q)
        return Polygon(out)

    def clip(self, region):
        """The part inside region, as a new Polygon.
        region = Rect (cuts in x and y) or Box (cuts in x, y and z). Each side of it is one clip_plane."""
        shape = self.clip_plane((region.x0, 0, 0), (1, 0, 0))     #keep x >= x0
        shape = shape.clip_plane((region.x1, 0, 0), (-1, 0, 0))   #keep x <= x1
        shape = shape.clip_plane((0, region.y0, 0), (0, 1, 0))    #keep y >= y0
        shape = shape.clip_plane((0, region.y1, 0), (0, -1, 0))   #keep y <= y1
        if isinstance(region, Box):
            shape = shape.clip_plane((0, 0, region.z0), (0, 0, 1))    #keep z >= z0
            shape = shape.clip_plane((0, 0, region.z1), (0, 0, -1))   #keep z <= z1
        return shape