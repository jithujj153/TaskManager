from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(
    title = "Task Management API",
    version= "1.0.0"
)

# Pydantic Schemas

class TaskCreate(BaseModel):
    title : str = Field(min_length=1)
    description : str =  ""
    completed : bool = False

class TaskUpdate(BaseModel):
    title : str | None = Field(default=None, min_length=1)
    description: str | None = None
    completed: bool | None = None

class Task(TaskCreate):
    id: int

#temporary in memory storage
tasks : dict[int, Task] = {} 
next_task_id = 1

#home endpoint
@app.get("/")
def home():
    return {"message":"Welcome to task manager"}

#create endpoint
@app.post("/tasks", response_model=Task, status_code=201)
def create_task(task: TaskCreate):
    global next_task_id

    new_task = Task(
        id = next_task_id,
        title= task.title,
        description = task.description,
        completed= task.completed
    )

    tasks[next_task_id]= new_task
    next_task_id +=1
    
    return new_task

#read all tasks 
@app.get("/tasks", response_model=Task)
def get_tasks():
    return list(tasks.values)

#get task by id
@app.get("/tasks/{task_id}", response_model=Task)
def get_task_by_id(task_id: int):
    if task_id not in tasks:
        return HTTPException(
            status_code= 404,
            detail="Task not found"
        )
    return tasks[task_id]

#UPDATE an entire task
@app.put("/tasks/{task_id}", response_model=Task)
def replace_task(task_id:int, task: TaskCreate):
    if task_id not in tasks:
        return HTTPException(
            status_code=404,
            detail="Task not found"
        )
    
    updated_task = Task(
        id = task_id,
        title = task.title,
        description= task.description,
        completed= task.completed
    )

    tasks[task_id]= updated_task

    return updated_task


#PATCH a task 
@app.patch("/tasks/{task_id}", response_model=Task)
def update_task(task_id: int, task: TaskUpdate):
    if task_id not in tasks:
        raise HTTPException(
            status_code=404,
            detail= "task not found"
        )
    
    existing_task = tasks[task_id]

    update_data = task.model_dump(exclude_unset=True)

    if any(value is None for value in update_data.values()):
        raise HTTPException(
            status_code=422,
            details= " Tasks cannot be none"
        )
    
    updated_task = existing_task.model_copy(update=update_data)

    tasks[task_id] = update_task

    return update_task

#delete a task
@app.delete("/tasks/{task_id}", status_code= 204)
def delete_task(task_id:int):
    if task_id not in tasks:
        raise HTTPException(
            status_code= 422,
            details = "Tasks not found"
        )
    
    del tasks[task_id]

