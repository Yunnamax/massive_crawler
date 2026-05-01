from dataclasses import dataclass, asdict

@dataclass
class GagPost:
    post_id: str
    title: str
    url: str
    upvotes: int
    comments: int

    def to_dict(self):
        return asdict(self)