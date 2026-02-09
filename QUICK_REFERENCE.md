# AT&T CR Workflow System - Quick Reference

## 🎯 Role Summary

```
┌─────────────────────────────────────────────────────────────────┐
│                         ROLE COMPARISON                         │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  👨‍💼 ADMIN                                                      │
│  ├─ Onboard projects                                           │
│  ├─ Manage users                                               │
│  ├─ Configure templates                                        │
│  ├─ View all workflows                                         │
│  └─ System administration                                      │
│                                                                 │
│  🎯 PRODUCT OWNER                                              │
│  ├─ Build custom workflows                                     │
│  ├─ Define horizontal stages                                   │
│  ├─ Define vertical sub-stages                                 │
│  ├─ Assign approvers                                           │
│  ├─ Send notifications                                         │
│  └─ Manage own projects only                                   │
│                                                                 │
│  👁️ STAKEHOLDER                                                │
│  ├─ View all workflows (READ-ONLY)                            │
│  ├─ Monitor progress                                           │
│  ├─ View audit logs                                            │
│  ├─ Export reports                                             │
│  └─ No modification rights                                     │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🔑 Default Login Credentials

```
ADMIN
Email:    admin@att.com
Password: password123
Role:     System Administrator

PRODUCT OWNER
Email:    john.smith@att.com
Password: password123
Role:     Project Manager / Team Lead

STAKEHOLDER
Email:    jane.doe@att.com
Password: password123
Role:     Executive / Viewer
```

⚠️ **Change these passwords in production!**

---

## 📋 Quick Actions by Role

### Admin Actions
```bash
# Onboard new project
POST /admin/projects
{
  "name": "Project Name",
  "department": "Network Operations",
  "owner_id": 2
}

# Create user
POST /admin/users
{
  "email": "user@att.com",
  "name": "User Name",
  "role": "product_owner"
}
```

### Product Owner Actions
```bash
# Build workflow
POST /workflows/build
{
  "project_id": 1,
  "workflow_name": "CR-2024-001",
  "stages": [...]
}

# Update approvers
PUT /stages/1/approvers
[
  {"name": "John Doe", "email": "john@att.com"}
]

# Send reminder
POST /notifications/reminder
{
  "workflow_id": 1,
  "stage_id": 1
}
```

### Stakeholder Actions
```bash
# View workflows
GET /workflows

# View specific workflow
GET /workflows/1

# View audit log
GET /audit-log/1
```

---

## 🎨 Workflow Builder Patterns

### Pattern 1: Simple Linear Approval
```
[Stage 1] → [Stage 2] → [Stage 3] → [Stage 4]
```
**Use for:** Policy updates, simple deployments

### Pattern 2: Hierarchical with Sub-stages
```
[Stage 1] → [Stage 2] → [Stage 3]
               ├─ Sub 1
               ├─ Sub 2
               └─ Sub 3
```
**Use for:** Complex technical reviews

### Pattern 3: Multi-track Parallel
```
[Stage 1] → [Stage 2a] → [Stage 3]
         → [Stage 2b] →
         → [Stage 2c] →
```
**Use for:** Multi-team coordination

---

## 🏷️ AT&T Workflow Templates

| Template | Use Case | Stages |
|----------|----------|--------|
| **Network Infrastructure** | Network changes | 4 stages, 3 sub-stages |
| **Service Deployment** | New services | 4 stages |
| **Policy & Compliance** | Governance | 4 stages |

---

## 🎯 Common Workflows

### 1. Network Infrastructure Change
```
Business Assessment → Technical Review → CAB → Executive
                          ├─ Design
                          ├─ Security
                          └─ Capacity
```

### 2. Service Deployment
```
Requirements → Development → QA → Production
```

### 3. Policy Update
```
Draft → Legal → Stakeholder Feedback → Executive
```

---

## 📊 Status Color Codes

| Status | Color | Meaning |
|--------|-------|---------|
| 🟢 **Completed** | Green | Stage finished |
| 🟡 **In Progress** | Yellow | Currently active |
| ⚪ **Pending** | Yellow | Waiting to start |
| ⚫ **Not Started** | Gray | Future stage |
| 🔴 **Rejected** | Red | Denied |

---

## 🚀 Quick Start Commands

```bash
# 1. Start Backend
python backend_api_rbac.py

# 2. Test Login (Admin)
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@att.com","password":"password123"}'

# 3. Get Workflows (with token)
curl -X GET http://localhost:8000/workflows \
  -H "Authorization: Bearer YOUR_TOKEN"

# 4. Open Demo
# Open att_workflow_demo.html in browser
```

---

## 🔐 Token Usage

```javascript
// Login and save token
const response = await fetch('/auth/login', {
  method: 'POST',
  body: JSON.stringify({
    email: 'admin@att.com',
    password: 'password123'
  })
});

const { access_token } = await response.json();

// Use token in requests
fetch('/workflows', {
  headers: {
    'Authorization': `Bearer ${access_token}`
  }
});
```

---

## 📱 Demo Navigation

```
Landing Page
├─ Select "Admin" → Admin Dashboard
│  ├─ Onboard Project
│  ├─ Manage Users
│  └─ View Stats
│
├─ Select "Product Owner" → Workflow Builder
│  ├─ Choose Template
│  ├─ Define Stages
│  └─ Assign Approvers
│
└─ Select "Stakeholder" → View-Only Dashboard
   ├─ View Progress
   └─ Monitor Status
```

---

## 🎓 Learning Path

### Week 1: Admin Basics
- [ ] System overview
- [ ] User creation
- [ ] Project onboarding
- [ ] Template configuration

### Week 2: Product Owner
- [ ] Workflow builder
- [ ] Stage definition
- [ ] Approver management
- [ ] Notification setup

### Week 3: Advanced Features
- [ ] Custom templates
- [ ] Integration setup
- [ ] Analytics dashboard
- [ ] Reporting

---

## 📞 Support Contacts

| Issue | Contact |
|-------|---------|
| Login problems | it-support@att.com |
| Workflow issues | workflow-admin@att.com |
| Feature requests | product-team@att.com |
| Technical bugs | dev-support@att.com |

---

## 🔧 Troubleshooting

### Cannot login
```bash
# Check backend is running
curl http://localhost:8000/health

# Verify credentials
# Use default passwords above
```

### Token expired
```bash
# Re-login to get new token
# Tokens expire after 8 hours
```

### Cannot create workflow
```bash
# Check role - must be Product Owner or Admin
# Verify project exists
# Ensure stage names are unique
```

### Permission denied
```bash
# Verify token is valid
# Check role matches required permissions
# See permissions matrix in guide
```

---

## 📈 Key Metrics

| Metric | Target |
|--------|--------|
| Approval Time | < 24 hours |
| Workflow Creation | < 5 minutes |
| System Uptime | 99.9% |
| User Adoption | > 80% |

---

## ✅ Pre-Flight Checklist

Before going live:
- [ ] Change default passwords
- [ ] Configure SMTP for emails
- [ ] Set up SSL/TLS
- [ ] Configure backup strategy
- [ ] Train admins
- [ ] Train product owners
- [ ] Test notification system
- [ ] Verify integrations

---

## 🎯 Success Tips

1. **Start Simple** - Use templates first
2. **Train Early** - Get users familiar before launch
3. **Monitor Usage** - Track adoption metrics
4. **Gather Feedback** - Iterate based on user input
5. **Document Processes** - Create internal guides

---

**Quick Reference v2.0**  
**AT&T CR Approval Workflow System**  
**January 2026**
