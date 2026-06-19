# arcgis_models.py
"""
Models để parse và validate dữ liệu từ ArcGIS Feature Service
"""
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, field_validator


class ArcGISGeometry(BaseModel):
    """Model cho geometry của feature (Point)"""
    x: float = Field(..., description="Kinh độ (Longitude)")
    y: float = Field(..., description="Vĩ độ (Latitude)")
    spatialReference: Optional[Dict[str, Any]] = Field(None, description="Hệ tọa độ")


class ArcGISAttributes(BaseModel):
    """Model cho attributes của feature"""
    OBJECTID: int = Field(..., description="ID duy nhất của feature")
    
    # Các trường tùy chọn - tùy thuộc vào cấu trúc layer của bạn
    # Bạn có thể thêm các trường khác tùy theo dữ liệu thực tế
    longitude: Optional[float] = None
    latitude: Optional[float] = None
    
    # Cho phép các trường động khác
    class Config:
        extra = "allow"  # Cho phép các field không khai báo


class ArcGISFeature(BaseModel):
    """Model cho một feature đầy đủ"""
    attributes: ArcGISAttributes
    geometry: Optional[ArcGISGeometry] = None
    
    def to_flat_dict(self) -> Dict[str, Any]:
        """
        Chuyển đổi feature thành dictionary phẳng với tọa độ
        Ưu tiên lấy tọa độ từ geometry, nếu không có thì lấy từ attributes
        """
        result = self.attributes.model_dump()
        
        # Nếu có geometry, extract tọa độ
        if self.geometry:
            result['longitude'] = self.geometry.x
            result['latitude'] = self.geometry.y
        
        return result


class ArcGISError(BaseModel):
    """Model cho error response từ ArcGIS"""
    code: int
    message: str
    details: Optional[List[str]] = None


class ArcGISResponse(BaseModel):
    """Model cho toàn bộ response từ ArcGIS Feature Service"""
    features: List[ArcGISFeature] = Field(default_factory=list)
    error: Optional[ArcGISError] = None
    
    # Metadata fields
    objectIdFieldName: Optional[str] = None
    globalIdFieldName: Optional[str] = None
    geometryType: Optional[str] = None
    spatialReference: Optional[Dict[str, Any]] = None
    fields: Optional[List[Dict[str, Any]]] = None
    
    @field_validator('features', mode='before')
    @classmethod
    def validate_features(cls, v):
        """Đảm bảo features luôn là list"""
        if v is None:
            return []
        return v
    
    def has_error(self) -> bool:
        """Kiểm tra xem response có lỗi không"""
        return self.error is not None
    
    def to_dataframe_records(self) -> List[Dict[str, Any]]:
        """
        Chuyển đổi tất cả features thành list of dictionaries
        để dễ dàng tạo pandas DataFrame
        """
        return [feature.to_flat_dict() for feature in self.features]


# ============================================================================
# Helper Functions
# ============================================================================

def parse_arcgis_response(raw_json: Dict[str, Any]) -> ArcGISResponse:
    """
    Parse raw JSON từ ArcGIS thành ArcGISResponse model
    
    Args:
        raw_json: Dictionary từ response.json()
        
    Returns:
        ArcGISResponse object đã được validate
        
    Raises:
        ValidationError: Nếu dữ liệu không đúng format
    """
    return ArcGISResponse.model_validate(raw_json)
