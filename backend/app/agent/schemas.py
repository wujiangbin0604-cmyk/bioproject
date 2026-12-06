from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, model_validator
from backend.app.platform2.engine import ExperimentConfig

DatasetID = Literal['pancan', 'gse4290', 'gse44076', 'gse45827']
Method = Literal['anova', 'variance', 'coefficient', 'srg', 'srg_v2', 'mrmr']

class Strict(BaseModel):
    model_config = ConfigDict(extra='forbid', allow_inf_nan=False)

class Constraints(Strict):
    target_macro_f1: float = Field(.90, ge=0, le=1)
    max_features: int = Field(50, ge=1, le=500)
    min_stability: float | None = Field(None, ge=0, le=1)
    max_redundancy: float | None = Field(None, ge=0, le=1)
    max_robustness_drop: float | None = Field(None, ge=0, le=1)
    max_experiments: int = Field(4, ge=1, le=20)
    min_candidates: int = Field(1, ge=1, le=20)
    max_seconds: int = Field(900, ge=10, le=7200)
    max_tool_calls: int = Field(60, ge=8, le=200)
    max_fits: int = Field(200, ge=3, le=1000)

    @model_validator(mode='after')
    def candidate_budget(self):
        if self.min_candidates > self.max_experiments:
            raise ValueError('最少候选数超过实验次数预算')
        return self

class ResearchRequest(Strict):
    goal: str = Field(min_length=2, max_length=4000)
    dataset_id: DatasetID | None = None
    session_id: str | None = Field(None, pattern=r'^[a-f0-9]{32}$')
    project_id: str = Field('default', pattern=r'^[a-zA-Z0-9_-]{1,64}$')
    constraints: Constraints = Field(default_factory=Constraints)
    methods: list[Method] = Field(default=['anova', 'variance', 'srg_v2', 'mrmr'], min_length=1, max_length=6)
    algorithms: list[Literal['linear_svc', 'logistic_regression', 'random_forest', 'rbf_svm']] = Field(default=['linear_svc'], min_length=1, max_length=4)
    folds: int = Field(3, ge=2, le=10)
    seed: int = Field(42, ge=0, le=2147483647)
    mode: Literal['adaptive', 'fixed'] = 'adaptive'

class AgentExperimentConfig(ExperimentConfig):
    selection: Method = 'anova'
    k: int = Field(50, ge=1, le=500)

class Message(Strict):
    content: str = Field(min_length=2, max_length=4000)

class Empty(Strict):
    pass

class DatasetArgs(Strict):
    dataset_id: DatasetID

class ImportArgs(DatasetArgs):
    download: bool = False

class SelectArgs(DatasetArgs):
    selection: Method = 'anova'
    k: int = Field(50, ge=1, le=500)
    seed: int = Field(42, ge=0, le=2147483647)

class ExperimentArgs(AgentExperimentConfig):
    pass

class TaskArgs(Strict):
    experiment_id: str = Field(pattern=r'^[a-f0-9]{32}$')

class CompareArgs(Strict):
    experiment_ids: list[str] = Field(min_length=1, max_length=12)

class RobustnessArgs(TaskArgs):
    strengths: list[float] = Field(default=[.05, .1, .2], min_length=1, max_length=5)

class PredictArgs(DatasetArgs):
    model_id: str = Field(pattern=r'^[a-f0-9]{32}$')
    csv: str = Field(min_length=3, max_length=5*1024*1024)

class SearchArgs(Strict):
    query: str = Field('', max_length=100)
