from fastapi import status
import pytest
from Test.conftest import db, client

def test_getAllBorrowing_success(db, client, multiple_borrow):
   response = client.get("/borrowings")
   assert response.status_code == status.HTTP_200_OK


def test_deleteBorrowing_successfull(db, client, simple_borrow):
    borrow_id = simple_borrow.borrow_id
    response = client.delete(f"/borrowings/{borrow_id}")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["message"] == "Borrowing deleted successfully"