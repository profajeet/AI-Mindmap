from pydantic import BaseModel


class ContentSection(BaseModel):
    heading: str
    text: str


class ParsedContent(BaseModel):
    source_type: str
    title: str
    sections: list[ContentSection]


class SubPoint(BaseModel):
    point: str
    details: list[str] = []


class Topic(BaseModel):
    title: str
    color: str
    points: list[SubPoint] = []


class MindMapData(BaseModel):
    rootLabel: str
    topics: list[Topic]


class NodeState(BaseModel):
    id: str
    collapsed: bool = False
    x: float
    y: float


class SourceInfo(BaseModel):
    filename: str
    source_type: str
    char_count: int


class MindMapResponse(BaseModel):
    rootLabel: str
    sourceInfo: SourceInfo
    topics: list[Topic]
    generatedAt: str
    provider: str
    model: str


class MindMapSession(BaseModel):
    version: str = "1.0"
    createdAt: str
    updatedAt: str
    sourceInfo: SourceInfo
    provider: str
    model: str
    mapData: MindMapData
    nodeStates: list[NodeState]


class ProviderUpdateRequest(BaseModel):
    llm_model: str
    llm_api_base: str = ""


class HealthResponse(BaseModel):
    status: str
    llm_model: str
    llm_api_base: str
    llm_reachable: bool
