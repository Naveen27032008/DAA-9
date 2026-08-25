from flask import Flask, request, render_template_string

app = Flask(__name__)

def first_fit(items, capacity=1.0):
    bins = []
    bin_contents = []
    for item in items:
        placed = False
        for i, space in enumerate(bins):
            if space >= item:
                bins[i] -= item
                bin_contents[i].append(item)
                placed = True
                break
        if not placed:
            bins.append(capacity - item)
            bin_contents.append([item])
    return bin_contents

def first_fit_decreasing(items, capacity=1.0):
    return first_fit(sorted(items, reverse=True), capacity)

def best_fit_decreasing(items, capacity=1.0):
    sorted_items = sorted(items, reverse=True)
    bins = []
    bin_contents = []
    for item in sorted_items:
        best_idx = -1
        best_space = float('inf')
        for i, space in enumerate(bins):
            if space >= item and space - item < best_space:
                best_space = space - item
                best_idx = i
        if best_idx >= 0:
            bins[best_idx] -= item
            bin_contents[best_idx].append(item)
        else:
            bins.append(capacity - item)
            bin_contents.append([item])
    return bin_contents

@app.route("/", methods=["GET", "POST"])
def index():
    result = ""
    if request.method == "POST":
        raw_items = request.form["items"].strip().split(",")
        items = [float(x) for x in raw_items]
        capacity = float(request.form.get("capacity", 1.0))

        lower_bound = -(-sum(items) // capacity)

        ff_bins  = first_fit(items, capacity)
        ffd_bins = first_fit_decreasing(items, capacity)
        bfd_bins = best_fit_decreasing(items, capacity)

        result += f"Items: {items}<br>"
        result += f"Capacity: {capacity}<br>"
        result += f"Sum of items: {sum(items)}<br>"
        result += f"Lower bound on bins: {int(lower_bound)}<br><br>"

        def display_bins(label, bins):
            out = f"<b>{label}</b>: {len(bins)} bins<br>"
            for i, b in enumerate(bins, 1):
                used = sum(b)
                bar = "#" * int(used * 20)
                out += f"&nbsp;&nbsp;Bin {i}: {b} | Used: {used:.1f} [{bar}]<br>"
            return out

        result += display_bins("First Fit (FF)", ff_bins)
        result += "<br>" + display_bins("First Fit Decreasing (FFD)", ffd_bins)
        result += "<br>" + display_bins("Best Fit Decreasing (BFD)", bfd_bins)

        result += f"<br><b>Summary:</b> Lower Bound={int(lower_bound)}, FF={len(ff_bins)}, FFD={len(ffd_bins)}, BFD={len(bfd_bins)}"

    return render_template_string("""
        <h2>Bin Packing Solver</h2>
        <form method="post">
            <label>Enter Items (comma-separated):</label><br>
            <input type="text" name="items" size="40" value="0.5,0.7,0.3,0.9,0.2,0.6,0.8,0.4,0.1,0.5"><br><br>
            <label>Capacity (default=1.0):</label><br>
            <input type="text" name="capacity" value="1.0"><br><br>
            <input type="submit" value="Solve Bin Packing">
        </form>
        <hr>
        <div>{{result|safe}}</div>
    """, result=result)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
