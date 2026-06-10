from fastapi import FastAPI, Depends, HTTPException;
from schemas import Todo as TodoSchema, TodoCreate;
from sqlalchemy.orm import Session;
from database import SessionLocal, Base, engine;
from models import Todo as TodoModel;
Base.metadata.create_all(bind=engine);

app = FastAPI();

# Dependency to get DB session
def get_db():
    db = SessionLocal();
    try:
        yield db;
    finally:
        db.close(); 

# POST - Create a new todo item
@app.post("/todos", response_model=TodoSchema) 
def create_todo(todo: TodoCreate, db: Session = Depends(get_db)):
    db_todo = TodoModel(**todo.dict());
    db.add(db_todo);
    db.commit();
    db.refresh(db_todo);
    return db_todo;

# GET - Retrieve all todo items
@app.get("/todos", response_model=list[TodoSchema])
def read_todos(db: Session = Depends(get_db)):
    return db.query(TodoModel).all();

# GET - Retrieve a single todo item by ID
@app.get("/todos/{todo_id}", response_model=TodoSchema)
def read_todo(todo_id: int, db: Session = Depends(get_db)):
    todo = db.query(TodoModel).filter(TodoModel.id == todo_id).first();
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found");
    return todo;

# PUT - Update a todo item by ID
@app.put("/todos/{todo_id}", response_model=TodoSchema)
def update_todo(todo_id: int, todo_update: TodoCreate, db: Session = Depends(get_db)):
    todo = db.query(TodoModel).filter(TodoModel.id == todo_id).first();
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found");
    for key, value in todo_update.dict().items():
        setattr(todo, key, value);
    db.commit();
    db.refresh(todo);
    return todo;

# DELETE - Delete a todo item by ID
@app.delete("/todos/{todo_id}")
def delete_todo(todo_id: int, db: Session = Depends(get_db)):           
    todo = db.query(TodoModel).filter(TodoModel.id == todo_id).first();
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found");
    db.delete(todo);
    db.commit();
    return {"detail": "Todo deleted successfully"};