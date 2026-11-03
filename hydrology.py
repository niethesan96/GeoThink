"""Deterministic D8 terrain processing, independent of optional GIS engines.

Depressions use Priority-Flood (Barnes et al., 2014). HAND follows the
downstream drainage network (Nobre et al., 2011), never Euclidean distance.
"""
import heapq
from collections import deque

import numpy as np
from scipy.ndimage import binary_erosion

D8 = ((1, 0, 1), (2, 1, 1), (4, 1, 0), (8, 1, -1),
      (16, 0, -1), (32, -1, -1), (64, -1, 0), (128, -1, 1))
REVERSE = {1: 16, 2: 32, 4: 64, 8: 128, 16: 1, 32: 2, 64: 4, 128: 8}


def priority_flood(elevation, valid):
    """Fill pits to spill elevation and retain acyclic routing across flats.

    Raster edges and cells adjoining NoData are open drainage boundaries.
    """
    filled = elevation.astype(np.float64).copy()
    boundary = valid & ~binary_erosion(valid, structure=np.ones((3, 3)), border_value=0)
    seen = ~valid.copy()
    direction = np.zeros(valid.shape, dtype=np.uint8)
    heap = [(float(filled[r, c]), int(r), int(c)) for r, c in zip(*np.where(boundary))]
    heapq.heapify(heap)
    seen[boundary] = True
    rows, cols = valid.shape
    while heap:
        height, r, c = heapq.heappop(heap)
        for code, dr, dc in D8:
            rr, cc = r + dr, c + dc
            if 0 <= rr < rows and 0 <= cc < cols and not seen[rr, cc]:
                seen[rr, cc] = True
                filled[rr, cc] = max(height, filled[rr, cc])
                direction[rr, cc] = REVERSE[code]
                heapq.heappush(heap, (float(filled[rr, cc]), rr, cc))
    return filled, direction


def flow_direction(elevation, valid, flat_direction, dx=1.0, dy=1.0):
    """Choose steepest downhill slope; use Priority-Flood parents on flats."""
    result = flat_direction.copy()
    best = np.zeros(elevation.shape, dtype=np.float64)
    rows, cols = elevation.shape
    for code, dr, dc in D8:
        rs = slice(max(0, -dr), min(rows, rows - dr))
        cs = slice(max(0, -dc), min(cols, cols - dc))
        rn = slice(max(0, dr), min(rows, rows + dr))
        cn = slice(max(0, dc), min(cols, cols + dc))
        slope = (elevation[rs, cs] - elevation[rn, cn]) / np.hypot(dc * dx, dr * dy)
        select = valid[rs, cs] & valid[rn, cn] & (slope > best[rs, cs])
        result[rs, cs][select] = code
        best[rs, cs][select] = slope[select]
    result[~valid] = 0
    return result


def drainage_graph(direction, valid):
    rows, cols = direction.shape
    downstream = np.full(direction.size, -1, dtype=np.int64)
    for code, dr, dc in D8:
        rr, cc = np.where((direction == code) & valid)
        nr, nc = rr + dr, cc + dc
        inside = (nr >= 0) & (nr < rows) & (nc >= 0) & (nc < cols)
        rr, cc, nr, nc = rr[inside], cc[inside], nr[inside], nc[inside]
        keep = valid[nr, nc]
        downstream[rr[keep] * cols + cc[keep]] = nr[keep] * cols + nc[keep]
    degree = np.bincount(downstream[downstream >= 0], minlength=direction.size)
    queue = deque(np.flatnonzero(valid.ravel() & (degree == 0)).tolist())
    order = []
    while queue:
        cell = queue.popleft()
        order.append(cell)
        dest = downstream[cell]
        if dest >= 0:
            degree[dest] -= 1
            if degree[dest] == 0:
                queue.append(int(dest))
    if len(order) != int(valid.sum()):
        raise ValueError("D8 drainage network contains a cycle")
    return downstream, order


def accumulation(direction, valid):
    downstream, order = drainage_graph(direction, valid)
    counts = valid.astype(np.int64).ravel()
    for cell in order:
        dest = downstream[cell]
        if dest >= 0:
            counts[dest] += counts[cell]
    return counts.reshape(direction.shape)


def hand(elevation, direction, streams, valid, nodata=-9999.0):
    downstream, order = drainage_graph(direction, valid)
    drainage = np.full(elevation.size, -1, dtype=np.int64)
    stream_cells = np.flatnonzero(streams.ravel() & valid.ravel())
    if not stream_cells.size:
        raise ValueError("No stream cells found; lower the stream threshold")
    drainage[stream_cells] = stream_cells
    for cell in reversed(order):
        if drainage[cell] < 0 and downstream[cell] >= 0:
            drainage[cell] = drainage[downstream[cell]]
    result = np.full(elevation.size, nodata, dtype=np.float32)
    connected = drainage >= 0
    heights = elevation.ravel()
    result[connected] = np.maximum(0, heights[connected] - heights[drainage[connected]])
    return result.reshape(elevation.shape)
