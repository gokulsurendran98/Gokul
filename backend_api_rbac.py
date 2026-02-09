"""
CR Approval Workflow System - Enhanced Backend with RBAC
AT&T Implementation with Admin, Product Owner, and Stakeholder roles
"""

from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr
from typing import List, Optional, Dict
from datetime import datetime, timedelta
import duckdb
import json
import jwt
import hashlib

app = FastAPI(title="AT&T CR Approval Workflow API", version="2.0.0")

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security Configuration
SECRET_KEY = "your-secret-key-change-in-production"
ALGORITHM = "HS256"
security = HTTPBearer()

DB_PATH = "workflow_system.db"

# ==================== MODELS ====================

class UserRole(BaseModel):
    """User role enumeration"""
    ADMIN = "admin"
    PRODUCT_OWNER = "product_owner"
    STAKEHOLDER = "stakeholder"
    APPROVER = "approver"

class User(BaseModel):
    id: Optional[int] = None
    email: EmailStr
    name: str
    role: str
    organization: str = "AT&T"
    department: Optional[str] = None
    created_at: Optional[datetime] = None

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class LoginResponse(BaseModel):
    access_token: str
    token_type: str
    user: User

class Project(BaseModel):
    id: Optional[int] = None
    name: str
    description: str
    department: str
    owner_id: int
    status: str = "active"
    template_type: Optional[str] = None
    created_at: Optional[datetime] = None
    created_by: Optional[str] = None

class WorkflowTemplate(BaseModel):
    id: Optional[int] = None
    name: str
    description: str
    category: str
    stages_config: List[Dict]
    is_default: bool = False

class StageDefinition(BaseModel):
    name: str
    description: str
    order_index: int
    is_required: bool = True
    parent_stage_name: Optional[str] = None
    approver_roles: List[str] = []

class WorkflowBuilder(BaseModel):
    project_id: int
    workflow_name: str
    workflow_description: str
    stages: List[StageDefinition]

class Approver(BaseModel):
    id: Optional[int] = None
    name: str
    email: EmailStr
    role: Optional[str] = None

class SubStage(BaseModel):
    id: Optional[int] = None
    name: str
    description: str
    status: str = "not_started"
    approvers: List[Approver] = []
    parent_stage_id: Optional[int] = None

class Stage(BaseModel):
    id: Optional[int] = None
    name: str
    description: str
    status: str = "not_started"
    approvers: List[Approver] = []
    sub_stages: List[SubStage] = []
    workflow_id: Optional[int] = None
    order_index: int = 0

class Workflow(BaseModel):
    id: Optional[int] = None
    project_id: int
    name: str
    description: str
    status: str = "not_started"
    stages: List[Stage] = []
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    created_by: Optional[str] = None

# ==================== DATABASE INITIALIZATION ====================

def init_database():
    """Initialize database with enhanced schema for RBAC"""
    conn = duckdb.connect(DB_PATH)
    
    # Users table
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            email VARCHAR UNIQUE,
            name VARCHAR,
            password_hash VARCHAR,
            role VARCHAR,
            organization VARCHAR,
            department VARCHAR,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Projects table
    conn.execute("""
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY,
            name VARCHAR,
            description VARCHAR,
            department VARCHAR,
            owner_id INTEGER,
            status VARCHAR,
            template_type VARCHAR,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            created_by VARCHAR,
            FOREIGN KEY (owner_id) REFERENCES users(id)
        )
    """)
    
    # Workflow templates table
    conn.execute("""
        CREATE TABLE IF NOT EXISTS workflow_templates (
            id INTEGER PRIMARY KEY,
            name VARCHAR,
            description VARCHAR,
            category VARCHAR,
            stages_config JSON,
            is_default BOOLEAN,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Workflows table
    conn.execute("""
        CREATE TABLE IF NOT EXISTS workflows (
            id INTEGER PRIMARY KEY,
            project_id INTEGER,
            name VARCHAR,
            description VARCHAR,
            status VARCHAR,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            created_by VARCHAR,
            FOREIGN KEY (project_id) REFERENCES projects(id)
        )
    """)
    
    # Stages table
    conn.execute("""
        CREATE TABLE IF NOT EXISTS stages (
            id INTEGER PRIMARY KEY,
            workflow_id INTEGER,
            name VARCHAR,
            description VARCHAR,
            status VARCHAR,
            order_index INTEGER,
            parent_stage_id INTEGER,
            approvers JSON,
            FOREIGN KEY (workflow_id) REFERENCES workflows(id)
        )
    """)
    
    # Notifications table
    conn.execute("""
        CREATE TABLE IF NOT EXISTS notifications (
            id INTEGER PRIMARY KEY,
            workflow_id INTEGER,
            stage_id INTEGER,
            notification_type VARCHAR,
            recipient_email VARCHAR,
            status VARCHAR,
            sent_at TIMESTAMP,
            message VARCHAR,
            FOREIGN KEY (workflow_id) REFERENCES workflows(id),
            FOREIGN KEY (stage_id) REFERENCES stages(id)
        )
    """)
    
    # Audit log table
    conn.execute("""
        CREATE TABLE IF NOT EXISTS audit_log (
            id INTEGER PRIMARY KEY,
            user_email VARCHAR,
            action VARCHAR,
            resource_type VARCHAR,
            resource_id INTEGER,
            details VARCHAR,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Create sequences
    conn.execute("CREATE SEQUENCE IF NOT EXISTS user_seq START 1")
    conn.execute("CREATE SEQUENCE IF NOT EXISTS project_seq START 1")
    conn.execute("CREATE SEQUENCE IF NOT EXISTS template_seq START 1")
    conn.execute("CREATE SEQUENCE IF NOT EXISTS workflow_seq START 1")
    conn.execute("CREATE SEQUENCE IF NOT EXISTS stage_seq START 1")
    conn.execute("CREATE SEQUENCE IF NOT EXISTS notification_seq START 1")
    conn.execute("CREATE SEQUENCE IF NOT EXISTS audit_seq START 1")
    
    conn.close()

def create_default_data():
    """Create default users, templates, and sample data"""
    conn = duckdb.connect(DB_PATH)
    
    # Check if users exist
    user_count = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    if user_count == 0:
        # Create default users
        users = [
            ("admin@att.com", "Admin User", "admin", "Network Operations"),
            ("product.owner@att.com", "John Smith", "product_owner", "Digital Services"),
            ("stakeholder@att.com", "Jane Doe", "stakeholder", "Executive Team"),
            ("approver@att.com", "Mike Johnson", "approver", "Engineering")
        ]
        
        for email, name, role, dept in users:
            # Simple hash (in production, use bcrypt)
            pwd_hash = hashlib.sha256("password123".encode()).hexdigest()
            conn.execute("""
                INSERT INTO users (id, email, name, password_hash, role, organization, department)
                VALUES (nextval('user_seq'), ?, ?, ?, ?, 'AT&T', ?)
            """, (email, name, pwd_hash, role, dept))
    
    # Create AT&T-specific workflow templates
    template_count = conn.execute("SELECT COUNT(*) FROM workflow_templates").fetchone()[0]
    if template_count == 0:
        templates = [
            {
                "name": "Network Infrastructure Change",
                "description": "Standard approval process for network infrastructure modifications",
                "category": "Infrastructure",
                "stages": [
                    {"name": "Business Impact Assessment", "description": "Evaluate business impact and requirements", "required_roles": ["product_owner"]},
                    {"name": "Technical Review", "description": "Architecture and technical feasibility", "required_roles": ["approver"], 
                     "sub_stages": [
                         {"name": "Design Review", "description": "Network design validation"},
                         {"name": "Security Assessment", "description": "Security impact analysis"},
                         {"name": "Capacity Planning", "description": "Resource and capacity review"}
                     ]},
                    {"name": "Change Advisory Board", "description": "CAB approval for implementation", "required_roles": ["approver"]},
                    {"name": "Executive Approval", "description": "Final executive sign-off", "required_roles": ["stakeholder"]}
                ]
            },
            {
                "name": "Service Deployment",
                "description": "New service or feature deployment approval",
                "category": "Deployment",
                "stages": [
                    {"name": "Requirements Review", "description": "Validate service requirements", "required_roles": ["product_owner"]},
                    {"name": "Development Sign-off", "description": "Code and development completion", "required_roles": ["approver"]},
                    {"name": "QA Certification", "description": "Quality assurance approval", "required_roles": ["approver"]},
                    {"name": "Production Readiness", "description": "Final production deployment approval", "required_roles": ["approver", "stakeholder"]}
                ]
            },
            {
                "name": "Policy & Compliance Update",
                "description": "Updates to organizational policies and compliance standards",
                "category": "Governance",
                "stages": [
                    {"name": "Policy Draft Review", "description": "Initial policy document review", "required_roles": ["product_owner"]},
                    {"name": "Legal Review", "description": "Legal compliance assessment", "required_roles": ["approver"]},
                    {"name": "Stakeholder Feedback", "description": "Gather stakeholder input", "required_roles": ["stakeholder"]},
                    {"name": "Executive Approval", "description": "C-level approval", "required_roles": ["stakeholder"]}
                ]
            }
        ]
        
        for template in templates:
            conn.execute("""
                INSERT INTO workflow_templates (id, name, description, category, stages_config, is_default)
                VALUES (nextval('template_seq'), ?, ?, ?, ?, true)
            """, (template["name"], template["description"], template["category"], 
                  json.dumps(template["stages"]), True))
    
    conn.close()

@app.on_event("startup")
async def startup_event():
    init_database()
    create_default_data()

def get_db():
    return duckdb.connect(DB_PATH)

# ==================== AUTHENTICATION ====================

def create_access_token(data: dict):
    """Create JWT access token"""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(hours=8)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Verify JWT token and return user data"""
    try:
        token = credentials.credentials
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

def require_role(allowed_roles: List[str]):
    """Dependency to check user role"""
    def role_checker(token_data: dict = Depends(verify_token)):
        if token_data.get("role") not in allowed_roles:
            raise HTTPException(
                status_code=403,
                detail=f"Access denied. Required roles: {allowed_roles}"
            )
        return token_data
    return role_checker

# ==================== AUTH ENDPOINTS ====================

@app.post("/auth/login", response_model=LoginResponse)
async def login(request: LoginRequest):
    """Login endpoint"""
    conn = get_db()
    
    pwd_hash = hashlib.sha256(request.password.encode()).hexdigest()
    
    user = conn.execute("""
        SELECT id, email, name, role, organization, department, created_at
        FROM users
        WHERE email = ? AND password_hash = ?
    """, (request.email, pwd_hash)).fetchone()
    
    conn.close()
    
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    user_data = {
        "id": user[0],
        "email": user[1],
        "name": user[2],
        "role": user[3],
        "organization": user[4],
        "department": user[5]
    }
    
    access_token = create_access_token(user_data)
    
    return LoginResponse(
        access_token=access_token,
        token_type="bearer",
        user=User(**user_data)
    )

@app.get("/auth/me", response_model=User)
async def get_current_user(token_data: dict = Depends(verify_token)):
    """Get current user info"""
    return User(**token_data)

# ==================== ADMIN ENDPOINTS ====================

@app.post("/admin/users", dependencies=[Depends(require_role(["admin"]))])
async def create_user(user: User, password: str, token_data: dict = Depends(verify_token)):
    """Admin: Create new user"""
    conn = get_db()
    
    pwd_hash = hashlib.sha256(password.encode()).hexdigest()
    
    try:
        conn.execute("""
            INSERT INTO users (id, email, name, password_hash, role, organization, department)
            VALUES (nextval('user_seq'), ?, ?, ?, ?, ?, ?)
        """, (user.email, user.name, pwd_hash, user.role, user.organization, user.department))
        
        user_id = conn.execute("SELECT MAX(id) FROM users").fetchone()[0]
        
        # Audit log
        conn.execute("""
            INSERT INTO audit_log (id, user_email, action, resource_type, resource_id, details)
            VALUES (nextval('audit_seq'), ?, 'CREATE_USER', 'USER', ?, ?)
        """, (token_data["email"], user_id, f"Created user: {user.email}"))
        
        conn.close()
        return {"message": "User created successfully", "user_id": user_id}
    except Exception as e:
        conn.close()
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/admin/users", dependencies=[Depends(require_role(["admin"]))])
async def list_users():
    """Admin: List all users"""
    conn = get_db()
    
    users = conn.execute("""
        SELECT id, email, name, role, organization, department, created_at
        FROM users
        ORDER BY created_at DESC
    """).fetchall()
    
    conn.close()
    
    return [
        {
            "id": u[0],
            "email": u[1],
            "name": u[2],
            "role": u[3],
            "organization": u[4],
            "department": u[5],
            "created_at": u[6]
        }
        for u in users
    ]

@app.post("/admin/projects", dependencies=[Depends(require_role(["admin"]))])
async def onboard_project(project: Project, token_data: dict = Depends(verify_token)):
    """Admin: Onboard new project"""
    conn = get_db()
    
    conn.execute("""
        INSERT INTO projects (id, name, description, department, owner_id, status, template_type, created_by)
        VALUES (nextval('project_seq'), ?, ?, ?, ?, ?, ?, ?)
    """, (project.name, project.description, project.department, project.owner_id,
          project.status, project.template_type, token_data["email"]))
    
    project_id = conn.execute("SELECT MAX(id) FROM projects").fetchone()[0]
    
    # Audit log
    conn.execute("""
        INSERT INTO audit_log (id, user_email, action, resource_type, resource_id, details)
        VALUES (nextval('audit_seq'), ?, 'ONBOARD_PROJECT', 'PROJECT', ?, ?)
    """, (token_data["email"], project_id, f"Onboarded project: {project.name}"))
    
    conn.close()
    return {"message": "Project onboarded successfully", "project_id": project_id}

@app.get("/admin/projects")
async def list_projects(token_data: dict = Depends(verify_token)):
    """List all projects (filtered by role)"""
    conn = get_db()
    
    if token_data["role"] == "admin":
        # Admin sees all projects
        projects = conn.execute("""
            SELECT p.id, p.name, p.description, p.department, p.owner_id, p.status, 
                   p.template_type, p.created_at, p.created_by, u.name as owner_name
            FROM projects p
            LEFT JOIN users u ON p.owner_id = u.id
            ORDER BY p.created_at DESC
        """).fetchall()
    elif token_data["role"] == "product_owner":
        # Product owners see their projects
        projects = conn.execute("""
            SELECT p.id, p.name, p.description, p.department, p.owner_id, p.status,
                   p.template_type, p.created_at, p.created_by, u.name as owner_name
            FROM projects p
            LEFT JOIN users u ON p.owner_id = u.id
            WHERE p.owner_id = ?
            ORDER BY p.created_at DESC
        """, (token_data["id"],)).fetchall()
    else:
        # Stakeholders see all projects (read-only)
        projects = conn.execute("""
            SELECT p.id, p.name, p.description, p.department, p.owner_id, p.status,
                   p.template_type, p.created_at, p.created_by, u.name as owner_name
            FROM projects p
            LEFT JOIN users u ON p.owner_id = u.id
            ORDER BY p.created_at DESC
        """).fetchall()
    
    conn.close()
    
    return [
        {
            "id": p[0],
            "name": p[1],
            "description": p[2],
            "department": p[3],
            "owner_id": p[4],
            "status": p[5],
            "template_type": p[6],
            "created_at": p[7],
            "created_by": p[8],
            "owner_name": p[9]
        }
        for p in projects
    ]

# ==================== TEMPLATE ENDPOINTS ====================

@app.get("/templates")
async def get_templates():
    """Get available workflow templates"""
    conn = get_db()
    
    templates = conn.execute("""
        SELECT id, name, description, category, stages_config, is_default, created_at
        FROM workflow_templates
        ORDER BY category, name
    """).fetchall()
    
    conn.close()
    
    return [
        {
            "id": t[0],
            "name": t[1],
            "description": t[2],
            "category": t[3],
            "stages_config": json.loads(t[4]) if t[4] else [],
            "is_default": t[5],
            "created_at": t[6]
        }
        for t in templates
    ]

@app.get("/templates/{template_id}")
async def get_template(template_id: int):
    """Get specific template details"""
    conn = get_db()
    
    template = conn.execute("""
        SELECT id, name, description, category, stages_config, is_default
        FROM workflow_templates
        WHERE id = ?
    """, (template_id,)).fetchone()
    
    conn.close()
    
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")
    
    return {
        "id": template[0],
        "name": template[1],
        "description": template[2],
        "category": template[3],
        "stages_config": json.loads(template[4]) if template[4] else []
    }

# ==================== PRODUCT OWNER ENDPOINTS ====================

@app.post("/workflows/build", dependencies=[Depends(require_role(["product_owner", "admin"]))])
async def build_workflow(builder: WorkflowBuilder, token_data: dict = Depends(verify_token)):
    """Product Owner: Build custom workflow"""
    conn = get_db()
    
    # Create workflow
    conn.execute("""
        INSERT INTO workflows (id, project_id, name, description, status, created_by)
        VALUES (nextval('workflow_seq'), ?, ?, ?, 'not_started', ?)
    """, (builder.project_id, builder.workflow_name, builder.workflow_description, token_data["email"]))
    
    workflow_id = conn.execute("SELECT MAX(id) FROM workflows").fetchone()[0]
    
    # Create stages
    stage_map = {}  # Map stage names to IDs for parent references
    
    for stage_def in builder.stages:
        parent_id = None
        if stage_def.parent_stage_name and stage_def.parent_stage_name in stage_map:
            parent_id = stage_map[stage_def.parent_stage_name]
        
        conn.execute("""
            INSERT INTO stages (id, workflow_id, name, description, status, order_index, parent_stage_id, approvers)
            VALUES (nextval('stage_seq'), ?, ?, ?, 'not_started', ?, ?, '[]')
        """, (workflow_id, stage_def.name, stage_def.description, stage_def.order_index, parent_id))
        
        stage_id = conn.execute("SELECT MAX(id) FROM stages").fetchone()[0]
        stage_map[stage_def.name] = stage_id
    
    # Audit log
    conn.execute("""
        INSERT INTO audit_log (id, user_email, action, resource_type, resource_id, details)
        VALUES (nextval('audit_seq'), ?, 'BUILD_WORKFLOW', 'WORKFLOW', ?, ?)
    """, (token_data["email"], workflow_id, f"Built workflow: {builder.workflow_name}"))
    
    conn.close()
    return {"message": "Workflow created successfully", "workflow_id": workflow_id}

@app.get("/workflows")
async def get_workflows(token_data: dict = Depends(verify_token)):
    """Get workflows (filtered by role)"""
    conn = get_db()
    
    workflows = []
    
    if token_data["role"] == "stakeholder":
        # Stakeholders see all workflows (read-only)
        workflow_rows = conn.execute("""
            SELECT w.id, w.project_id, w.name, w.description, w.status, w.created_at, w.updated_at, w.created_by,
                   p.name as project_name
            FROM workflows w
            LEFT JOIN projects p ON w.project_id = p.id
            ORDER BY w.created_at DESC
        """).fetchall()
    elif token_data["role"] == "product_owner":
        # Product owners see their project workflows
        workflow_rows = conn.execute("""
            SELECT w.id, w.project_id, w.name, w.description, w.status, w.created_at, w.updated_at, w.created_by,
                   p.name as project_name
            FROM workflows w
            LEFT JOIN projects p ON w.project_id = p.id
            WHERE p.owner_id = ?
            ORDER BY w.created_at DESC
        """, (token_data["id"],)).fetchall()
    else:
        # Admins and approvers see all
        workflow_rows = conn.execute("""
            SELECT w.id, w.project_id, w.name, w.description, w.status, w.created_at, w.updated_at, w.created_by,
                   p.name as project_name
            FROM workflows w
            LEFT JOIN projects p ON w.project_id = p.id
            ORDER BY w.created_at DESC
        """).fetchall()
    
    for w_row in workflow_rows:
        workflow = {
            "id": w_row[0],
            "project_id": w_row[1],
            "name": w_row[2],
            "description": w_row[3],
            "status": w_row[4],
            "created_at": w_row[5],
            "updated_at": w_row[6],
            "created_by": w_row[7],
            "project_name": w_row[8],
            "stages": []
        }
        
        # Get stages
        stage_rows = conn.execute("""
            SELECT id, name, description, status, order_index, approvers
            FROM stages
            WHERE workflow_id = ? AND parent_stage_id IS NULL
            ORDER BY order_index
        """, (workflow["id"],)).fetchall()
        
        for s_row in stage_rows:
            stage = {
                "id": s_row[0],
                "name": s_row[1],
                "description": s_row[2],
                "status": s_row[3],
                "order_index": s_row[4],
                "approvers": json.loads(s_row[5]) if s_row[5] else [],
                "sub_stages": []
            }
            
            # Get sub-stages
            sub_rows = conn.execute("""
                SELECT id, name, description, status, order_index, approvers
                FROM stages
                WHERE parent_stage_id = ?
                ORDER BY order_index
            """, (stage["id"],)).fetchall()
            
            for ss_row in sub_rows:
                sub_stage = {
                    "id": ss_row[0],
                    "name": ss_row[1],
                    "description": ss_row[2],
                    "status": ss_row[3],
                    "approvers": json.loads(ss_row[5]) if ss_row[5] else []
                }
                stage["sub_stages"].append(sub_stage)
            
            workflow["stages"].append(stage)
        
        workflows.append(workflow)
    
    conn.close()
    return workflows

@app.put("/stages/{stage_id}/approvers")
async def update_approvers(
    stage_id: int,
    approvers: List[Approver],
    token_data: dict = Depends(verify_token)
):
    """Update stage approvers (Product Owner or Admin only)"""
    if token_data["role"] not in ["product_owner", "admin"]:
        raise HTTPException(status_code=403, detail="Only Product Owners and Admins can manage approvers")
    
    conn = get_db()
    
    approvers_json = json.dumps([a.dict() for a in approvers])
    conn.execute("""
        UPDATE stages SET approvers = ? WHERE id = ?
    """, (approvers_json, stage_id))
    
    # Audit log
    conn.execute("""
        INSERT INTO audit_log (id, user_email, action, resource_type, resource_id, details)
        VALUES (nextval('audit_seq'), ?, 'UPDATE_APPROVERS', 'STAGE', ?, ?)
    """, (token_data["email"], stage_id, f"Updated approvers for stage {stage_id}"))
    
    conn.close()
    return {"message": "Approvers updated successfully"}

@app.get("/health")
async def health_check():
    """Health check"""
    return {"status": "healthy", "version": "2.0.0"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
