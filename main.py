from enum import IntEnum
from typing import List, Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

api = FastAPI()


class Priority(IntEnum):
    LOW = 3
    MEDIUM = 2
    HIGH = 1


class TodoBase(BaseModel):
    todo_name: str = Field(
        ..., min_length=3, max_length=512, description="Name of todo"
    )
    todo_desc: str = Field(..., description="Description of the todo")
    priority: Priority = Field(default=Priority.LOW, description="Priority of the todo")


class Todo(TodoBase):
    todo_id: int = Field(..., description="Unique identifier for the TODO")


class TodoCreate(TodoBase):
    pass


class TodoUpdate(BaseModel):
    todo_name: Optional[str] = Field(
        None, min_length=3, max_length=512, description="Name of todo"
    )
    todo_desc: Optional[str] = Field(None, description="Description of the todo")
    priority: Optional[Priority] = Field(None, description="Priority of the todo")


all_todos = [
    Todo(
        todo_id=1,
        todo_name="Sports",
        todo_desc="Some sport stuff",
    ),
    Todo(
        todo_id=2,
        todo_name="Meditation",
        todo_desc="Some meditation stuff",
    ),
    Todo(
        todo_id=3,
        todo_name="Therapy",
        todo_desc="Some therapy stuff",
        priority=Priority.MEDIUM,
    ),
    Todo(
        todo_id=4,
        todo_name="Gaming",
        todo_desc="Some gaming stuff",
        priority=Priority.HIGH,
    ),
]

# WARN : All numbers are treated as string, need type conversion


@api.get("/")  # what method should the api use and where is the endpoint
def index():
    return {"message": "Hello World"}


# NOTE: E.G. : localhost:8001/todos/1/
@api.get(
    "/todos/{todo_id}/", response_model=Todo
)  # {todo_id} is path parameter taken from db/list in our case
def get_todo(todo_id: int):  # Todo id passed from path
    for todo in all_todos:
        if todo.todo_id == todo_id:
            return todo
        raise HTTPException(status_code=404, detail="Requested todo not found")


# NOTE: E.G. : localhost:8001/todos?first_n_todos=3
@api.get(
    "/todos", response_model=List[Todo]
)  # {todo_id} is path parameter taken from db/list in our case
def get_first_n_todos(first_n_todos: int = None):  # Todo id passed from path
    if first_n_todos:
        return all_todos[:first_n_todos]
    else:
        return all_todos


@api.post("/todos/", response_model=Todo)
def create_todo(todo: TodoCreate):
    new_todo_id = max(todo.todo_id for todo in all_todos) + 1

    new_todo = Todo(
        todo_id=new_todo_id,
        todo_name=todo.todo_name,
        todo_desc=todo.todo_desc,
        priority=todo.priority,
    )

    all_todos.append(new_todo)
    return new_todo


@api.put("/todos/{todo_id}/", response_model=Todo)
def update_todo(todo_id: int, updated_todo: TodoUpdate):
    for todo in all_todos:
        if todo.todo_id == todo_id:
            if updated_todo.todo_name is not None:
                todo.todo_name = updated_todo.todo_name
            if updated_todo.todo_desc is not None:
                todo.todo_desc = updated_todo.todo_desc
            if updated_todo.priority is not None:
                todo.priority = updated_todo.priority
            return todo
    raise HTTPException(status_code=404, detail="Todo not found")


@api.delete("/todos/{todo_id}/", response_model=Todo)
def delete_todo(todo_id: int):
    for index, todo in enumerate(all_todos):
        if todo.todo_id == todo_id:
            deleted_todo = all_todos.pop(index)
            return deleted_todo

    raise HTTPException(status_code=404, detail="Requested todo not found")
