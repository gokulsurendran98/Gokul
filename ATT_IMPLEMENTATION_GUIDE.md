# AT&T CR Approval Workflow System - Implementation Guide

## 🎯 Overview

This enhanced version provides **Role-Based Access Control (RBAC)** with three distinct user roles tailored for AT&T's organizational structure:

1. **Admin** - System administration and project onboarding
2. **Product Owner** - Workflow creation and management
3. **Stakeholder** - Read-only access for executive oversight

---

## 🏢 AT&T-Specific Features

### Branding
- AT&T blue color scheme (#00447C, #009FDB)
- Corporate styling and typography
- AT&T Globe logo integration
- Professional enterprise design

### Workflow Templates
Pre-configured templates for common AT&T scenarios:
1. **Network Infrastructure Change** - Network modifications and upgrades
2. **Service Deployment** - New service rollouts
3. **Policy & Compliance Update** - Governance and compliance changes

### Department Integration
- Network Operations
- Digital Services
- Public Safety (FirstNet)
- Engineering
- Executive Team

---

## 👥 Role Definitions

### 1. Admin Role

**Capabilities:**
- ✅ Onboard new projects
- ✅ Create and manage users
- ✅ Assign project owners
- ✅ View all projects and workflows
- ✅ Access system-wide analytics
- ✅ Configure workflow templates
- ✅ Manage departments and teams

**Use Cases:**
- IT Operations team managing the system
- Setting up new initiatives
- User provisioning and deprovisioning
- System configuration

**Access Scope:** Full system access

---

### 2. Product Owner Role

**Capabilities:**
- ✅ Create custom workflows using builder
- ✅ Define horizontal stages (main approval steps)
- ✅ Define vertical sub-stages (detailed approval steps)
- ✅ Assign approvers to each stage
- ✅ Modify workflows for their projects
- ✅ Send reminder notifications
- ✅ Track workflow progress
- ✅ Manage stage transitions

**Use Cases:**
- Project managers defining approval processes
- Team leads setting up change requests
- Service owners managing deployment pipelines
- Network engineers creating infrastructure CRs

**Access Scope:** Own projects only

**Workflow Builder Features:**
```
1. Choose template or start from scratch
2. Define main stages (horizontal timeline)
   - Business Impact Assessment
   - Technical Review
   - QA Approval
   - Executive Sign-off
3. Add sub-stages (vertical hierarchy)
   - Under "Technical Review":
     * Design Review
     * Security Assessment
     * Capacity Planning
4. Assign approvers per stage
5. Configure notifications
6. Set dependencies and requirements
```

---

### 3. Stakeholder Role

**Capabilities:**
- ✅ View all workflows (read-only)
- ✅ Monitor approval progress
- ✅ See stage status and timeline
- ✅ View approver assignments
- ✅ Access workflow history
- ✅ Export reports
- ❌ Cannot modify workflows
- ❌ Cannot change approvers
- ❌ Cannot create projects

**Use Cases:**
- Executive leadership monitoring CRs
- Department heads tracking initiatives
- Compliance teams auditing processes
- Management oversight

**Access Scope:** Read-only access to all projects

---

## 🚀 Getting Started

### 1. Backend Setup

```bash
# Install dependencies
pip install -r requirements_rbac.txt

# Set environment variables
export ANTHROPIC_API_KEY="your-key"
export JWT_SECRET_KEY="your-secret-key"

# Start the enhanced backend
python backend_api_rbac.py
```

**Default Users Created:**
```
Admin:
  Email: admin@att.com
  Password: password123
  
Product Owner:
  Email: john.smith@att.com
  Password: password123
  
Stakeholder:
  Email: jane.doe@att.com
  Password: password123
```

### 2. Authentication Flow

```javascript
// Login
POST /auth/login
{
  "email": "admin@att.com",
  "password": "password123"
}

// Response
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user": {
    "id": 1,
    "email": "admin@att.com",
    "name": "Admin User",
    "role": "admin",
    "organization": "AT&T",
    "department": "IT Operations"
  }
}

// Use token in subsequent requests
Authorization: Bearer <access_token>
```

---

## 📋 API Endpoints by Role

### Admin Endpoints

```http
POST   /admin/users              # Create new user
GET    /admin/users              # List all users
POST   /admin/projects           # Onboard new project
GET    /admin/projects           # List all projects
DELETE /admin/users/{id}         # Delete user
PUT    /admin/users/{id}         # Update user
```

**Example: Onboard Project**
```json
POST /admin/projects
{
  "name": "5G Network Expansion - Dallas",
  "description": "Infrastructure upgrade for 5G deployment",
  "department": "Network Operations",
  "owner_id": 2,
  "status": "active",
  "template_type": "Network Infrastructure Change"
}
```

---

### Product Owner Endpoints

```http
POST   /workflows/build          # Build custom workflow
GET    /workflows                # List own workflows
PUT    /stages/{id}/approvers    # Manage approvers
PUT    /stages/{id}/status       # Update stage status
GET    /templates                # Get workflow templates
POST   /notifications/reminder   # Send reminders
```

**Example: Build Workflow**
```json
POST /workflows/build
{
  "project_id": 1,
  "workflow_name": "Dallas 5G Deployment CR-2024-001",
  "workflow_description": "Approval workflow for 5G infrastructure deployment",
  "stages": [
    {
      "name": "Business Impact Assessment",
      "description": "Evaluate business requirements",
      "order_index": 0,
      "is_required": true,
      "approver_roles": ["product_owner"]
    },
    {
      "name": "Technical Review",
      "description": "Technical feasibility and architecture",
      "order_index": 1,
      "is_required": true,
      "approver_roles": ["approver"]
    },
    {
      "name": "Design Review",
      "description": "Network design validation",
      "order_index": 0,
      "is_required": true,
      "parent_stage_name": "Technical Review",
      "approver_roles": ["approver"]
    },
    {
      "name": "Security Assessment",
      "description": "Security impact analysis",
      "order_index": 1,
      "is_required": true,
      "parent_stage_name": "Technical Review",
      "approver_roles": ["approver"]
    }
  ]
}
```

---

### Stakeholder Endpoints

```http
GET    /workflows                # View all workflows (read-only)
GET    /workflows/{id}           # View workflow details
GET    /audit-log/{id}           # View audit trail
GET    /projects                 # View all projects
```

---

## 🎨 Frontend Integration

### React Components Structure

```
src/
├── components/
│   ├── Admin/
│   │   ├── AdminDashboard.jsx
│   │   ├── ProjectOnboarding.jsx
│   │   ├── UserManagement.jsx
│   │   └── SystemStats.jsx
│   ├── ProductOwner/
│   │   ├── WorkflowBuilder.jsx
│   │   ├── StageManager.jsx
│   │   ├── ApproverAssignment.jsx
│   │   └── TemplateSelector.jsx
│   ├── Stakeholder/
│   │   ├── WorkflowViewer.jsx
│   │   ├── ProgressTimeline.jsx
│   │   └── AuditLogViewer.jsx
│   └── Shared/
│       ├── Header.jsx
│       ├── StatusIndicator.jsx
│       └── RoleGuard.jsx
└── utils/
    ├── auth.js
    ├── api.js
    └── permissions.js
```

### Role-Based Rendering

```jsx
import { useAuth } from './hooks/useAuth';

const WorkflowPage = () => {
  const { user } = useAuth();
  
  return (
    <div>
      {user.role === 'admin' && <AdminControls />}
      {user.role === 'product_owner' && <OwnerControls />}
      {user.role === 'stakeholder' && <ViewOnlyMode />}
    </div>
  );
};
```

---

## 🔧 Workflow Builder Guide

### For Product Owners

**Step 1: Choose Template or Custom**
- Select from AT&T templates
- Or start from scratch

**Step 2: Define Horizontal Stages**
Main approval steps in the workflow timeline:
```
[Business Review] → [Technical Review] → [QA] → [Exec Approval]
```

**Step 3: Add Vertical Sub-Stages**
Detailed steps under main stages:
```
Technical Review
├── Design Review
├── Security Assessment
└── Capacity Planning
```

**Step 4: Assign Approvers**
- Add approvers by name and email
- Specify role (e.g., Tech Lead, Security Lead)
- Set approval requirements (single or multiple)

**Step 5: Configure Notifications**
- Automatic reminders
- Escalation rules
- Status change notifications

---

## 📊 AT&T Workflow Templates

### 1. Network Infrastructure Change

**Stages:**
1. **Business Impact Assessment**
   - Evaluate service impact
   - Cost-benefit analysis
   - Timeline estimation

2. **Technical Review** (has sub-stages)
   - Design Review
   - Security Assessment
   - Capacity Planning

3. **Change Advisory Board (CAB)**
   - CAB presentation
   - Risk assessment
   - Implementation plan approval

4. **Executive Approval**
   - C-level sign-off
   - Budget authorization
   - Go-live approval

---

### 2. Service Deployment

**Stages:**
1. **Requirements Review**
2. **Development Sign-off**
3. **QA Certification**
4. **Production Readiness**

---

### 3. Policy & Compliance Update

**Stages:**
1. **Policy Draft Review**
2. **Legal Review**
3. **Stakeholder Feedback**
4. **Executive Approval**

---

## 🔐 Security Implementation

### JWT Authentication

```python
# Token structure
{
  "id": 1,
  "email": "user@att.com",
  "name": "User Name",
  "role": "product_owner",
  "organization": "AT&T",
  "department": "Engineering",
  "exp": 1234567890  # Expiration timestamp
}
```

### Role Permissions Matrix

| Action | Admin | Product Owner | Stakeholder |
|--------|-------|---------------|-------------|
| View workflows | ✅ All | ✅ Own | ✅ All |
| Create workflows | ✅ | ✅ | ❌ |
| Edit workflows | ✅ | ✅ Own | ❌ |
| Delete workflows | ✅ | ✅ Own | ❌ |
| Onboard projects | ✅ | ❌ | ❌ |
| Manage users | ✅ | ❌ | ❌ |
| Assign approvers | ✅ | ✅ Own | ❌ |
| Send notifications | ✅ | ✅ Own | ❌ |
| View audit logs | ✅ | ✅ Own | ✅ All |

---

## 📱 Demo Access

Open `att_workflow_demo.html` in your browser to explore:

1. **Admin Portal** - Project onboarding and user management
2. **Product Owner Portal** - Workflow builder with templates
3. **Stakeholder Portal** - Read-only workflow monitoring

**Role Selection:**
Click on any role card to see the corresponding interface.

---

## 🎯 Implementation Checklist

### Phase 1: Basic Setup (Week 1)
- [ ] Deploy backend with RBAC
- [ ] Configure AT&T branding
- [ ] Create default users
- [ ] Set up workflow templates
- [ ] Test authentication flow

### Phase 2: Admin Features (Week 2)
- [ ] Project onboarding interface
- [ ] User management dashboard
- [ ] Department configuration
- [ ] System analytics
- [ ] Audit logging

### Phase 3: Product Owner Features (Week 3)
- [ ] Workflow builder UI
- [ ] Template selector
- [ ] Stage management
- [ ] Approver assignment
- [ ] Notification configuration

### Phase 4: Stakeholder Features (Week 4)
- [ ] Read-only workflow view
- [ ] Progress timeline
- [ ] Report generation
- [ ] Export functionality
- [ ] Dashboard analytics

### Phase 5: Integration (Week 5-6)
- [ ] TWS integration
- [ ] Azure Data Lake connection
- [ ] Snowflake metrics
- [ ] SMTP/email service
- [ ] SSO implementation

---

## 🔗 Integration Points

### TWS (Tivoli Workload Scheduler)
```python
@app.post("/workflows/{id}/trigger-tws")
async def trigger_tws_job(workflow_id: int):
    # Trigger TWS job after approval
    pass
```

### Azure Data Lake Storage Gen2
```python
@app.post("/workflows/{id}/archive")
async def archive_to_azure(workflow_id: int):
    # Archive completed workflow
    pass
```

### Snowflake Analytics
```python
@app.post("/metrics/sync")
async def sync_to_snowflake():
    # Sync approval metrics
    pass
```

---

## 📞 Support & Customization

### Adding New Workflow Templates

```python
template = {
    "name": "Custom Template Name",
    "description": "Template description",
    "category": "Custom Category",
    "stages": [
        {
            "name": "Stage 1",
            "description": "Stage description",
            "required_roles": ["product_owner"],
            "sub_stages": [...]
        }
    ]
}

# Add via admin interface or API
POST /admin/templates
```

### Adding New Departments

```python
# Update department list in backend
DEPARTMENTS = [
    "Network Operations",
    "Digital Services",
    "Public Safety",
    "Engineering",
    "Your New Department"
]
```

---

## 🎓 Training Materials

### For Admins
1. System overview and architecture
2. Project onboarding process
3. User management best practices
4. Template configuration
5. Security and compliance

### For Product Owners
1. Workflow builder tutorial
2. Template selection guide
3. Approver management
4. Notification setup
5. Progress monitoring

### For Stakeholders
1. Dashboard navigation
2. Workflow status interpretation
3. Report generation
4. Audit log review
5. Export and analysis

---

## 🚀 Production Deployment

### Environment Variables

```bash
# Required
ANTHROPIC_API_KEY=your-key
JWT_SECRET_KEY=generate-strong-key
DB_PATH=production_workflow.db

# Optional
SMTP_HOST=smtp.att.com
SMTP_PORT=587
SMTP_USER=workflow@att.com
SMTP_PASSWORD=secure-password

# Integration
TWS_ENDPOINT=https://tws.att.com
AZURE_STORAGE_CONNECTION=your-connection-string
SNOWFLAKE_ACCOUNT=att-account
```

### Docker Deployment

```bash
# Build and deploy
docker-compose -f docker-compose-att.yml up -d

# Scale workers
docker-compose scale backend=3 agent=2
```

---

## 📈 Monitoring & Analytics

### Key Metrics
- Active workflows by department
- Average approval time per stage
- Bottleneck identification
- User activity tracking
- Completion rates
- SLA compliance

### Dashboard Views
- **Admin**: System-wide metrics
- **Product Owner**: Project-specific KPIs
- **Stakeholder**: Executive summary

---

## ✅ Success Criteria

1. **User Adoption**
   - 80%+ of CRs use the system
   - < 5 min workflow creation time
   - < 24 hr approval cycle time

2. **System Performance**
   - 99.9% uptime
   - < 2 sec page load time
   - Support 500+ concurrent users

3. **Business Impact**
   - 40% reduction in approval time
   - 90% process compliance
   - Improved audit trail visibility

---

## 📞 Contact & Support

**System Administrator:** admin@att.com
**Technical Support:** it-support@att.com
**Documentation:** https://workflow.att.com/docs

---

**Version:** 2.0.0  
**Last Updated:** January 2026  
**Organization:** AT&T Inc.
