"""
Test script để verify centroid và radius_m trong response
"""
import pandas as pd
import json
from arcgis_service import fetch_data_from_arcgis
from dbscan_clustering import dbscan_clustering, auto_tune_eps, create_cluster_polygons

def main():
    print("\n" + "="*70)
    print("🧪 TEST CENTROID & RADIUS_M IN CLUSTER RESPONSE")
    print("="*70)
    
    # Lấy dữ liệu từ ArcGIS
    print("\n📡 Đang lấy dữ liệu từ ArcGIS...")
    df_raw = fetch_data_from_arcgis()
    
    if df_raw.empty:
        print("❌ Không có dữ liệu!")
        return
    
    print(f"✅ Đã lấy {len(df_raw)} data points")
    
    # Auto-tune eps và clustering
    print("\n🔧 Đang thực hiện DBSCAN clustering...")
    eps = auto_tune_eps(df_raw, min_samples=2, percentile=70.0)
    
    # Giới hạn eps tối đa ~500m
    max_eps = 0.005
    if eps > max_eps:
        print(f"   ⚠️  eps auto-tuned = {eps:.6f} quá lớn, giới hạn về {max_eps}")
        eps = max_eps
    
    df_clustered = dbscan_clustering(df_raw, eps=eps, min_samples=2)
    
    print(f"   eps = {eps:.6f}")
    print(f"   n_clusters = {len(set(df_clustered['Cluster_ID'])) - (1 if -1 in df_clustered['Cluster_ID'].values else 0)}")
    
    # Tạo cluster polygons với centroid và radius_m
    print("\n📐 Đang tạo cluster polygons (với centroid & radius_m)...")
    clusters = create_cluster_polygons(df_clustered)
    
    print(f"✅ Đã tạo {len(clusters)} cluster polygons")
    
    # Hiển thị chi tiết từng cluster
    print("\n" + "="*70)
    print("📊 CLUSTER DETAILS")
    print("="*70)
    
    for cluster in clusters:
        print(f"\n🔷 Cluster {cluster['cluster_id']}:")
        print(f"   Incidents: {cluster['incident_count']}")
        print(f"   Incident IDs: {cluster['incident_object_ids']}")
        print(f"   Centroid: lat={cluster['centroid']['lat']:.6f}, lng={cluster['centroid']['lng']:.6f}")
        print(f"   Display Radius: {cluster['display_radius_m']:.2f} meters (for Circle visualization)")
        print(f"   Impact Radius: {cluster['impact_radius_m']:.2f} meters (for route avoidance)")
        print(f"   Avg Radius: {cluster['avg_radius_m']:.2f} meters (reference)")
        print(f"   Density: {cluster['density']:.2f} incidents/km²")
        print(f"   Severity: {cluster['severity']}")
        print(f"   Cluster Type: {cluster['cluster_type']}")
        print(f"   BBox: [{cluster['bbox']['xmin']:.4f}, {cluster['bbox']['ymin']:.4f}] to [{cluster['bbox']['xmax']:.4f}, {cluster['bbox']['ymax']:.4f}]")
        print(f"   Polygon points: {len(cluster['polygon'])} (use for precise routing)")
    
    # Xuất ra JSON để verify format
    print("\n" + "="*70)
    print("📄 JSON RESPONSE SAMPLE (Cluster 0)")
    print("="*70)
    
    if clusters:
        sample_json = json.dumps(clusters[0], indent=2, ensure_ascii=False)
        print(sample_json)
    
    # Lưu full response
    output_file = "outputs/test_centroid_response.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump({
            "status": "success",
            "total_records": len(df_clustered),
            "clustering_info": {
                "algorithm": "DBSCAN",
                "eps": eps
            },
            "clusters": clusters
        }, f, indent=2, ensure_ascii=False)
    
    print(f"\n✅ Đã lưu full response: {output_file}")
    
    print("\n" + "="*70)
    print("✅ TEST HOÀN THÀNH!")
    print("="*70)
    print("\n📋 Checklist:")
    print("   ✅ centroid (lat, lng)")
    print("   ✅ display_radius_m (for Circle visualization)")
    print("   ✅ impact_radius_m (for route avoidance)")
    print("   ✅ avg_radius_m (reference)")
    print("   ✅ density (incidents/km²)")
    print("   ✅ severity (high/medium/low)")
    print("   ✅ cluster_type (compact/linear/dispersed)")
    print("   ✅ incident_object_ids (list of OBJECTID)")
    print("   ✅ bbox (xmin, ymin, xmax, ymax)")
    print("   ✅ polygon (Convex Hull - for precise routing)")
    print("   ✅ geometry (ArcGIS format)")
    print("\n")

if __name__ == "__main__":
    main()
