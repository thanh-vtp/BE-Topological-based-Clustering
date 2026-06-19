"""
Tạo bộ hình ảnh chuyên nghiệp cho báo cáo học thuật
Sử dụng dữ liệu thật từ ArcGIS
"""
import sys
import os
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.patheffects as pe
from matplotlib.patches import Circle, FancyArrowPatch
from matplotlib.gridspec import GridSpec
from scipy.spatial import ConvexHull

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from arcgis_service import fetch_data_from_arcgis
from dbscan_clustering import dbscan_clustering, auto_tune_eps, create_cluster_polygons, get_clustering_metrics

# Font setting (tránh lỗi unicode trên Windows)
plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['axes.unicode_minus'] = False

OUTPUT_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), '..', '..', 'outputs')
)
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ─────────────────────────────────────────────
# Load dữ liệu một lần duy nhất
# ─────────────────────────────────────────────
print("Fetching data from ArcGIS...")
df_raw = fetch_data_from_arcgis()
print(f"  Total records: {len(df_raw)}")

eps = auto_tune_eps(df_raw, min_samples=2, percentile=70.0)
if eps > 0.005:
    eps = 0.005

df_clustered = dbscan_clustering(df_raw, eps=eps, min_samples=2)
metrics      = get_clustering_metrics(df_clustered)
clusters     = create_cluster_polygons(df_clustered)

labels       = df_clustered['Cluster_ID'].values
core_mask    = df_clustered['Is_Core_Point'].values
lons         = df_clustered['longitude'].values
lats         = df_clustered['latitude'].values

n_clusters   = metrics['n_clusters']
n_noise      = metrics['n_noise']
sil          = metrics.get('silhouette_score', None)

CLUSTER_COLORS = plt.cm.tab10(np.linspace(0, 0.9, max(n_clusters, 1)))

# ═══════════════════════════════════════════════════════════════════
# HÌNH 1: Biểu đồ phân tán DBSCAN (core / border / noise)
# ═══════════════════════════════════════════════════════════════════
def fig1_scatter():
    fig, ax = plt.subplots(figsize=(11, 8))

    # Noise
    noise_m = (labels == -1)
    ax.scatter(lons[noise_m], lats[noise_m],
               c='#555555', s=45, marker='x', linewidths=1.5,
               label='Nhieu (Noise)', zorder=3, alpha=0.8)

    # Clusters
    for cid in range(n_clusters):
        col  = CLUSTER_COLORS[cid]
        mask = (labels == cid)

        # border points
        bdr = mask & ~core_mask
        ax.scatter(lons[bdr], lats[bdr],
                   c=[col], s=55, edgecolors='k', linewidths=0.6,
                   marker='o', alpha=0.55, zorder=4)

        # core points
        cr = mask & core_mask
        ax.scatter(lons[cr], lats[cr],
                   c=[col], s=120, edgecolors='k', linewidths=0.9,
                   marker='o', alpha=0.95, zorder=5,
                   label=f'Cum {cid} ({mask.sum()} diem)')

        # centroid label
        cx = float(lons[mask].mean())
        cy = float(lats[mask].mean())
        ax.annotate(f'C{cid}', (cx, cy),
                    fontsize=9, fontweight='bold', color='white',
                    ha='center', va='center', zorder=6,
                    bbox=dict(boxstyle='round,pad=0.25', fc=col, ec='k', lw=0.8))

    # Legend patches
    core_p  = mpatches.Patch(color='steelblue', label='Core Point (tam cum)')
    bdr_p   = mpatches.Patch(color='lightblue', alpha=0.6, label='Border Point (bien cum)')
    noise_p = mpatches.Patch(color='#555555',   label='Noise Point (nhieu)')

    title_txt = (
        'Hinh 1. Bieu do phan tan the hien cac cum du lieu\n'
        'duoc phat hien boi thuat toan DBSCAN\n'
        f'(n={len(df_raw)}, so cum={n_clusters}, so nhieu={n_noise}'
        + (f', Silhouette={sil:.4f}' if sil else '') + ')'
    )
    ax.set_title(title_txt, fontsize=12, pad=14)
    ax.set_xlabel('Kinh do (Longitude)', fontsize=11)
    ax.set_ylabel('Vi do (Latitude)',    fontsize=11)
    ax.legend(handles=[core_p, bdr_p, noise_p] +
              [mpatches.Patch(color=CLUSTER_COLORS[i], label=f'Cum {i} ({(labels==i).sum()} diem)')
               for i in range(n_clusters)],
              fontsize=8, loc='upper right', framealpha=0.9)
    ax.grid(True, alpha=0.25, linestyle='--')
    ax.tick_params(axis='both', labelsize=9)
    fig.tight_layout()

    path = os.path.join(OUTPUT_DIR, 'hinh1_dbscan_scatter.png')
    fig.savefig(path, dpi=200, bbox_inches='tight')
    plt.close(fig)
    print(f"  [OK] {path}")

# ═══════════════════════════════════════════════════════════════════
# HÌNH 2: K-Distance Graph (auto_tune_eps trực quan)
# ═══════════════════════════════════════════════════════════════════
def fig2_kdistance():
    from scipy.spatial import distance_matrix as dm
    X       = df_raw[['longitude', 'latitude']].dropna().values
    dist_m  = dm(X, X)
    k       = 2
    k_dists = sorted([np.sort(dist_m[i])[k] for i in range(len(X))])
    chosen  = float(np.percentile(k_dists, 70))

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(range(len(k_dists)), k_dists,
            color='steelblue', linewidth=2, label='k-distance (k=2)')
    ax.axhline(chosen, color='crimson', linewidth=1.8, linestyle='--',
               label=f'Eps chon = {chosen:.6f} (percentile 70%)')

    # Shade vùng chọn
    ax.fill_between(range(len(k_dists)), k_dists, chosen,
                    where=[kd <= chosen for kd in k_dists],
                    alpha=0.15, color='steelblue')

    ax.annotate(f'eps = {chosen:.6f}',
                xy=(len(k_dists)*0.55, chosen),
                xytext=(len(k_dists)*0.55, chosen * 2.2),
                fontsize=10, color='crimson',
                arrowprops=dict(arrowstyle='->', color='crimson', lw=1.5))

    ax.set_title(
        'Hinh 2. Do thi k-distance (k=2) de xac dinh tham so Epsilon (eps)\n'
        'Diem uon tren do thi la gia tri eps toi uu cho DBSCAN',
        fontsize=12, pad=12)
    ax.set_xlabel('STT diem du lieu (sap xep tang dan)', fontsize=11)
    ax.set_ylabel('k-distance (don vi do)',              fontsize=11)
    ax.legend(fontsize=10)
    ax.grid(True, alpha=0.3, linestyle='--')
    fig.tight_layout()

    path = os.path.join(OUTPUT_DIR, 'hinh2_kdistance_graph.png')
    fig.savefig(path, dpi=200, bbox_inches='tight')
    plt.close(fig)
    print(f"  [OK] {path}")

# ═══════════════════════════════════════════════════════════════════
# HÌNH 3: Chi tiết từng Cluster với Convex Hull polygon
# ═══════════════════════════════════════════════════════════════════
def fig3_cluster_detail():
    n_cols  = 3
    n_rows  = (n_clusters + n_cols - 1) // n_cols
    fig, axes = plt.subplots(n_rows, n_cols,
                             figsize=(5 * n_cols, 4.5 * n_rows))
    axes_flat = np.array(axes).flatten()

    for idx, cl in enumerate(clusters):
        ax  = axes_flat[idx]
        cid = cl['cluster_id']
        col = CLUSTER_COLORS[cid]
        mask = (labels == cid)

        pts_lon = lons[mask]
        pts_lat = lats[mask]
        c_lon   = cl['centroid']['lng']
        c_lat   = cl['centroid']['lat']
        r_disp  = cl['display_radius_m']

        # Scatter
        ax.scatter(pts_lon[core_mask[mask]], pts_lat[core_mask[mask]],
                   c=[col], s=90, edgecolors='k', lw=0.8,
                   zorder=4, label='Core')
        ax.scatter(pts_lon[~core_mask[mask]], pts_lat[~core_mask[mask]],
                   c=[col], s=50, edgecolors='k', lw=0.6,
                   alpha=0.5, zorder=4, marker='o', label='Border')

        # Convex Hull
        pts = np.column_stack([pts_lon, pts_lat])
        if len(pts) >= 3:
            try:
                hull = ConvexHull(pts)
                hv   = np.append(hull.vertices, hull.vertices[0])
                ax.plot(pts[hv, 0], pts[hv, 1],
                        '-', color=col, lw=1.6, alpha=0.8, label='Convex Hull')
                ax.fill(pts[hull.vertices, 0], pts[hull.vertices, 1],
                        color=col, alpha=0.12)
            except Exception:
                pass

        # Centroid
        ax.scatter([c_lon], [c_lat], marker='*', s=220,
                   c='white', edgecolors=col, lw=1.5, zorder=5)

        # Display-radius circle (scale from metres to degrees, rough)
        deg_per_m = 1 / 111_000
        circ = Circle((c_lon, c_lat), r_disp * deg_per_m,
                       fill=False, linestyle='--', color=col, lw=1.4,
                       alpha=0.7, label=f'Display r={r_disp:.0f}m')
        ax.add_patch(circ)

        sev_color = {'high': '#d62728', 'medium': '#ff7f0e', 'low': '#2ca02c'}
        sev = cl['severity']
        ax.set_title(
            f'Cum {cid}  |  {cl["incident_count"]} incidents\n'
            f'Severity: {sev.upper()}  |  Density: {cl["density"]:.0f}/km2\n'
            f'Type: {cl["cluster_type"]}',
            fontsize=9.5, color=sev_color.get(sev, 'black'))
        ax.set_xlabel('Longitude', fontsize=8)
        ax.set_ylabel('Latitude',  fontsize=8)
        ax.tick_params(labelsize=7)
        ax.legend(fontsize=7, loc='best')
        ax.grid(True, alpha=0.25, linestyle='--')

    # Ẩn axes thừa
    for ax in axes_flat[n_clusters:]:
        ax.set_visible(False)

    fig.suptitle(
        'Hinh 3. Chi tiet tung cum: Convex Hull Polygon, Centroid va Display Radius\n'
        'Du lieu thuc te (longitude, latitude) tu ArcGIS Feature Service',
        fontsize=13, y=1.01)
    fig.tight_layout()

    path = os.path.join(OUTPUT_DIR, 'hinh3_cluster_detail.png')
    fig.savefig(path, dpi=200, bbox_inches='tight')
    plt.close(fig)
    print(f"  [OK] {path}")

# ═══════════════════════════════════════════════════════════════════
# HÌNH 4: Dashboard tổng hợp (2×2 subplots)
# ═══════════════════════════════════════════════════════════════════
def fig4_dashboard():
    fig = plt.figure(figsize=(16, 12))
    gs  = GridSpec(2, 2, figure=fig, hspace=0.42, wspace=0.35)
    ax1 = fig.add_subplot(gs[0, 0])   # scatter
    ax2 = fig.add_subplot(gs[0, 1])   # bar: incidents per cluster
    ax3 = fig.add_subplot(gs[1, 0])   # bar: density
    ax4 = fig.add_subplot(gs[1, 1])   # pie: severity & noise

    # ── (A) Scatter overview ──────────────────────────────────────
    noise_m = (labels == -1)
    ax1.scatter(lons[noise_m], lats[noise_m],
                c='#888', s=30, marker='x', alpha=0.6, label='Noise')
    for cid in range(n_clusters):
        m = (labels == cid)
        ax1.scatter(lons[m], lats[m],
                    c=[CLUSTER_COLORS[cid]], s=70,
                    edgecolors='k', lw=0.5, alpha=0.85,
                    label=f'C{cid}')
        cx, cy = lons[m].mean(), lats[m].mean()
        ax1.text(cx, cy, str(cid), fontsize=8, fontweight='bold',
                 ha='center', va='center', color='white',
                 bbox=dict(boxstyle='round,pad=0.2',
                           fc=CLUSTER_COLORS[cid], ec='k', lw=0.6))
    ax1.set_title('(A) Phan bo khong gian cac cum', fontsize=11)
    ax1.set_xlabel('Longitude', fontsize=9)
    ax1.set_ylabel('Latitude',  fontsize=9)
    ax1.legend(fontsize=7, ncol=2, loc='upper right')
    ax1.grid(True, alpha=0.2, linestyle='--')
    ax1.tick_params(labelsize=8)

    # ── (B) Bar: incidents per cluster ───────────────────────────
    cids    = [cl['cluster_id']     for cl in clusters]
    counts  = [cl['incident_count'] for cl in clusters]
    sevs    = [cl['severity']       for cl in clusters]
    bar_colors = [{'high':'#d62728','medium':'#ff7f0e','low':'#2ca02c'}[s]
                  for s in sevs]
    bars = ax2.bar([f'C{c}' for c in cids], counts,
                   color=bar_colors, edgecolor='k', linewidth=0.7)
    for bar, cnt in zip(bars, counts):
        ax2.text(bar.get_x() + bar.get_width()/2,
                 bar.get_height() + 0.2,
                 str(cnt), ha='center', va='bottom',
                 fontsize=9, fontweight='bold')
    ax2.set_title('(B) So luong Incident theo tung Cum', fontsize=11)
    ax2.set_xlabel('Cluster ID', fontsize=9)
    ax2.set_ylabel('So luong incident', fontsize=9)
    ax2.tick_params(labelsize=9)
    ax2.grid(axis='y', alpha=0.3, linestyle='--')

    high_p  = mpatches.Patch(color='#d62728', label='High')
    med_p   = mpatches.Patch(color='#ff7f0e', label='Medium')
    low_p   = mpatches.Patch(color='#2ca02c', label='Low')
    ax2.legend(handles=[high_p, med_p, low_p], title='Severity',
               fontsize=8, title_fontsize=8)

    # ── (C) Bar: density ─────────────────────────────────────────
    densities = [cl['density'] for cl in clusters]
    ax3.barh([f'C{c}' for c in cids], densities,
             color=bar_colors, edgecolor='k', linewidth=0.7)
    for i, (val, sev) in enumerate(zip(densities, sevs)):
        ax3.text(val + 30, i, f'{val:.0f}',
                 va='center', ha='left', fontsize=8, fontweight='bold')
    ax3.set_title('(C) Mat do su co (incidents/km²)', fontsize=11)
    ax3.set_xlabel('Mat do (incidents/km²)', fontsize=9)
    ax3.set_ylabel('Cluster ID', fontsize=9)
    ax3.tick_params(labelsize=9)
    ax3.grid(axis='x', alpha=0.3, linestyle='--')
    ax3.invert_yaxis()

    # ── (D) Pie: distribution ─────────────────────────────────────
    pie_labels  = [f'Cum {c} ({cnt})' for c, cnt in zip(cids, counts)]
    pie_labels += [f'Noise ({n_noise})']
    pie_sizes   = counts + [n_noise]
    pie_colors  = list(CLUSTER_COLORS[:n_clusters]) + ['#cccccc']
    explode     = [0.04] * n_clusters + [0.08]

    wedges, texts, autotexts = ax4.pie(
        pie_sizes, labels=pie_labels, autopct='%1.1f%%',
        colors=pie_colors, explode=explode,
        startangle=140, textprops={'fontsize': 8})
    for at in autotexts:
        at.set_fontsize(8)
    ax4.set_title(
        f'(D) Phan bo diem du lieu\n'
        f'Tong: {len(df_raw)} | Silhouette: '
        + (f'{sil:.4f}' if sil else 'N/A'),
        fontsize=11)

    fig.suptitle(
        'Hinh 4. Dashboard tong hop: Ket qua phan cum DBSCAN\ntren du lieu su co giao thong thuc te',
        fontsize=14, y=1.01, fontweight='bold')

    path = os.path.join(OUTPUT_DIR, 'hinh4_dashboard.png')
    fig.savefig(path, dpi=200, bbox_inches='tight')
    plt.close(fig)
    print(f"  [OK] {path}")

# ═══════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════
if __name__ == '__main__':
    print("\n" + "="*60)
    print("GENERATING REPORT FIGURES")
    print("="*60)
    print("\nHinh 1: DBSCAN Scatter Plot...")
    fig1_scatter()
    print("Hinh 2: K-Distance Graph...")
    fig2_kdistance()
    print("Hinh 3: Cluster Detail (Convex Hull)...")
    fig3_cluster_detail()
    print("Hinh 4: Dashboard Tong hop...")
    fig4_dashboard()
    print("\n" + "="*60)
    print("HOAN THANH! 4 hinh da duoc luu vao: outputs/")
    print("="*60)
    print("  hinh1_dbscan_scatter.png")
    print("  hinh2_kdistance_graph.png")
    print("  hinh3_cluster_detail.png")
    print("  hinh4_dashboard.png")
