import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient
from main import app
from DataAccess.config.database import get_db, Base
from DataAccess.books.models import Book
from DataAccess.authors.models import Author
from datetime import date  # ← Add this import
from DataAccess.members.models import Member
from DataAccess.borrowings.models import Borrowing
from authentication.auth_token import verify_token

# Test Database Setup
TEST_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

# Create all tables
Base.metadata.create_all(bind=engine)
TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    """Override the get_db dependency for testing."""
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()

def override_verify_token():
    """Override the verify_token dependency for testing."""
    return True  # Always return True for testing purposes

# Override dependency before app starts
app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[verify_token] = override_verify_token

@pytest.fixture(scope="function")
def db():
    """
    Provide a test database session with transaction rollback for isolation.
    Each test gets a clean database state.
    """
    connection = engine.connect()
    transaction = connection.begin()
    session = TestSessionLocal(bind=connection)

    yield session

    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture
def client():
    """Provide FastAPI test client."""
    return TestClient(app)


@pytest.fixture
def sample_author(db):
    """Create a sample author for testing."""
    author = Author(first_name="J.K.", last_name="Rowling", birth_year=1965)
    db.add(author)
    db.flush()
    db.refresh(author)
    return author


@pytest.fixture
def sample_member(db):
    """Create a sample member for testing."""
    member = Member(first_name="John", last_name="Doe", email="john.doe@example.com", join_date=date(2024, 2, 5))
    db.add(member)
    db.flush()
    db.refresh(member)
    return member


@pytest.fixture
def simple_borrow(db, sample_member, sample_book):
    """Create a sample borrow record for testing."""
    # This fixture would create a sample borrow record
    borrowing  = Borrowing(member_id=sample_member.member_id, book_id=sample_book.book_id, borrow_date=date(2023, 1, 1), return_date=date(2023, 1, 20))
    db.add(borrowing)
    db.flush()
    db.refresh(borrowing)
    return borrowing


@pytest.fixture
def sample_book(db, sample_author):
    """Create a sample book for testing."""
    book = Book(
        title="Harry Potter and the Philosopher's Stone",
        author_id=sample_author.author_id,
        published_year=1997,
        genre="Fantasy",
        available_copies=5,
    )
    db.add(book)
    db.flush()
    db.refresh(book)
    return book

@pytest.fixture
def multiple_books(db, sample_author):
    """Create multiple sample books for testing."""
    books = [
        Book(
            title="Harry Potter and the Philosopher's Stone",
            author_id=sample_author.author_id,
            published_year=1997,
            genre="Fantasy",
            available_copies=5,
        ),
        Book(
            title="The Hobbit",
            author_id=sample_author.author_id,
            published_year=1937,
            genre="Fantasy",
            available_copies=3,
        ),
        Book(
            title="1984",
            author_id=sample_author.author_id,
            published_year=1949,
            genre="Dystopian",
            available_copies=2,
        ),
    ]
    db.add_all(books)
    db.flush()
    for book in books:
        db.refresh(book)
    return books

@pytest.fixture
def multiple_members(db):
    """Create multiple sample members for testing."""
    members = [
        Member(first_name="John", last_name="Doe", email="john.doe@example.com", join_date=date(2023, 1, 1)),
        Member(first_name="Jane", last_name="Smith", email="jane.smith@example.com", join_date=date(2023, 4, 2)),
        Member(first_name="Bob", last_name="Johnson", email="bob.johnson@example.com", join_date=date(2023, 1, 8)),
    ]
    db.add_all(members)
    db.flush()
    for member in members:
        db.refresh(member)
    return members


@pytest.fixture
def multiple_authors(db):
    """Create multiple sample authors for testing."""
    authors = [
        Author(first_name="John", last_name="Doe", birth_year=1980),
        Author(first_name="Jane", last_name="Smith", birth_year=1985),
        Author(first_name="Bob", last_name="Johnson", birth_year=1990),
    ]
    db.add_all(authors)
    db.flush()
    for author in authors:
        db.refresh(author)
    return authors


@pytest.fixture
def multiple_borrow(db, multiple_members, sample_book):
    """Create a sample borrow record for testing."""
    # This fixture would create a sample borrow record
    borrowings  = [
       Borrowing(member_id=multiple_members[0].member_id, book_id=sample_book.book_id, borrow_date=date(2023, 1, 1), return_date=date(2023, 1, 20)),
       Borrowing(member_id=multiple_members[0].member_id, book_id=sample_book.book_id,borrow_date=date(2024, 1, 1), return_date=date(2024, 1, 20)),
       Borrowing(member_id=multiple_members[0].member_id, book_id=sample_book.book_id, borrow_date=date(2025, 1, 1), return_date=date(2025, 1, 20)),
      ]
    db.add_all(borrowings)
    db.flush()
    for borrow in borrowings:
        db.refresh(borrow)
    return borrowings