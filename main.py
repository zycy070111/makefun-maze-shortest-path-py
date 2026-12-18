import os

# Maze shortest path: bidirectional level-by-level BFS over a flat byte grid.
# The maze bytes keep their '\n' row separators, which act as wall cells, and a
# padding row of '\n' above and below stops moves off the top/bottom edge.
# Left/right moves off a row land on a '\n', so nothing ever wraps around:
# not from one side of the grid to the other, and not from the end of a row
# to the start of the next.  Forward-visited cells are marked 0,
# backward-visited cells 1, open cells stay '.' (46); walls are '#' (35)
# and '\n' (10).
#
# Each step expands the smaller frontier by one whole level.  A cell the
# other side has visited but not yet expanded is exactly in its current
# frontier (expanded cells claim all their open neighbours), so meeting one
# at distance d_other from a cell at distance d gives the exact shortest
# path d + 1 + d_other.  A frontier of one cell in a corridor is walked
# directly, without allocating a list per step, up to a cap so the two
# sides stay balanced.  A maze with no walls at all is answered by the
# Manhattan distance.


def solve(maze):
    nl = maze.find(b"\n")
    stride = (len(maze) if nl < 0 else nl) + 1
    if not maze.endswith(b"\n"):
        maze += b"\n"
    pad = b"\n" * stride
    grid = bytearray(pad + maze + pad)
    start = grid.find(83)  # 'S'
    goal = grid.find(69)  # 'E'
    if grid.count(35) == 0:  # no '#': open grid
        sr, sc = divmod(start, stride)
        er, ec = divmod(goal, stride)
        return abs(sr - er) + abs(sc - ec)
    grid[start] = 0
    grid[goal] = 1
    front_f = [start]
    front_b = [goal]
    dist_f = 0
    dist_b = 0
    while front_f and front_b:
        if len(front_f) < len(front_b) or (
            len(front_f) == len(front_b) and dist_f <= dist_b
        ):
            front, dist, mark, other = front_f, dist_f, 0, 1
            forward = True
        else:
            front, dist, mark, other = front_b, dist_b, 1, 0
            forward = False
        other_dist = dist_b if forward else dist_f
        if len(front) == 1:
            # Walk a one-cell frontier along its corridor.
            cell = front[0]
            steps = 0
            while steps < 256:
                nxt_cell = -1
                open_count = 0
                for n in (cell - 1, cell + 1, cell - stride, cell + stride):
                    b = grid[n]
                    if b == 46:  # '.'
                        open_count += 1
                        nxt_cell = n
                    elif b == other:
                        return dist + 1 + other_dist
                if open_count != 1:
                    break
                grid[nxt_cell] = mark
                cell = nxt_cell
                dist += 1
                steps += 1
            else:
                front = [cell]
                if forward:
                    front_f, dist_f = front, dist
                else:
                    front_b, dist_b = front, dist
                continue
            if open_count == 0:
                return -1  # this side's whole region is explored
            front = [cell]
        nxt = []
        append = nxt.append
        for cell in front:
            n = cell - 1
            b = grid[n]
            if b == 46:
                grid[n] = mark
                append(n)
            elif b == other:
                return dist + 1 + other_dist
            n = cell + 1
            b = grid[n]
            if b == 46:
                grid[n] = mark
                append(n)
            elif b == other:
                return dist + 1 + other_dist
            n = cell - stride
            b = grid[n]
            if b == 46:
                grid[n] = mark
                append(n)
            elif b == other:
                return dist + 1 + other_dist
            n = cell + stride
            b = grid[n]
            if b == 46:
                grid[n] = mark
                append(n)
            elif b == other:
                return dist + 1 + other_dist
        if forward:
            front_f, dist_f = nxt, dist + 1
        else:
            front_b, dist_b = nxt, dist + 1
    return -1


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    answers = [str(solve(maze)) for maze in data.split(b"\n\n") if maze]
    out_name = os.path.splitext(name)[0] + ".out"
    with open(os.path.join(out_dir, out_name), "w") as f:
        f.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
