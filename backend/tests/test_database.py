import pytest
from sqlalchemy import inspect
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker

from app.database import Base, make_engine
from app.models import Chunk, Document, Prediction


@pytest.fixture()
def db(tmp_path):
    engine = make_engine(f"sqlite:///{(tmp_path / 'test.db').as_posix()}")
    Base.metadata.create_all(bind=engine)
    session = sessionmaker(bind=engine, expire_on_commit=False)()
    yield session
    session.close()
    engine.dispose()


def make_document():
    return Document(title="Tomato diseases", filename="tomato.pdf", status="ready")


def test_tables_are_created(db):
    tables = inspect(db.get_bind()).get_table_names()
    assert {"predictions", "documents", "chunks"} <= set(tables)


def test_prediction_round_trip(db):
    top = [{"label": "Tomato___Late_blight", "confidence": 0.91},
           {"label": "Tomato___Early_blight", "confidence": 0.05}]
    db.add(Prediction(filename="leaf.jpg", image_width=800, image_height=600,
                      status="confident", top_predictions=top))
    db.commit()

    saved = db.query(Prediction).one()
    assert saved.top_predictions == top
    assert saved.created_at is not None


def test_document_with_chunks(db):
    doc = make_document()
    doc.chunks = [
        Chunk(page_number=1, chunk_index=0, crop="tomato", text="Late blight causes dark lesions."),
        Chunk(page_number=2, chunk_index=1, crop="tomato", text="Remove infected plants."),
    ]
    db.add(doc)
    db.commit()

    assert db.query(Chunk).count() == 2
    assert db.query(Chunk).first().document.title == "Tomato diseases"


def test_deleting_a_document_deletes_its_chunks(db):
    doc = make_document()
    doc.chunks = [Chunk(page_number=1, chunk_index=0, text="Some text.")]
    db.add(doc)
    db.commit()

    db.delete(doc)
    db.commit()

    assert db.query(Document).count() == 0
    assert db.query(Chunk).count() == 0


def test_chunk_must_belong_to_an_existing_document(db):
    db.add(Chunk(document_id=999, page_number=1, chunk_index=0, text="Orphan chunk."))
    with pytest.raises(IntegrityError):
        db.commit()