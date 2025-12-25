"""
================================================================================
SHARP RECRUITER v3.5 - THE COMPLETE PLATFORM
================================================================================
One app to rule them all. 🚀

Modules:
- Dashboard & Revenue
- Recruit (Pipelines, Screening, Interviews, GitHub Sourcing)
- Sales (CRM, Deals, Call Analyzer)
- Content (Generator, Ghost Publishing)
- Outreach (Templates, Sequences)
- Intelligence (AI Assistant, Candidate Intel, Client Health, Market Data)
- Automation (Workflows)
- Settings & Admin

================================================================================
"""

import streamlit as st
import json
import re
import os
from datetime import datetime, date, timedelta
from typing import List, Dict, Optional, Tuple
from decimal import Decimal
import hashlib

# =============================================================================
# CONFIGURATION
# =============================================================================

st.set_page_config(
    page_title="Sharp Recruiter",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# App URLs for cross-linking (if running separate apps)
APP_CONFIG = {
    "name": "Sharp Recruiter",
    "version": "3.5.0",
    "tagline": "Less admin. More human.",
}

# Tier limits
TIER_LIMITS = {
    "free": {
        "pipelines": 2, "cvs": 10, "interviews": 5, "content": 5,
        "outreach": 10, "sales_calls": 0, "github_searches": 0,
        "workflows": 1, "market_reports": 0
    },
    "solo": {
        "pipelines": 10, "cvs": 100, "interviews": 50, "content": 50,
        "outreach": 100, "sales_calls": 0, "github_searches": 25,
        "workflows": 5, "market_reports": 2
    },
    "pro": {
        "pipelines": -1, "cvs": 500, "interviews": 200, "content": 200,
        "outreach": 500, "sales_calls": 50, "github_searches": 100,
        "workflows": 25, "market_reports": 10
    },
    "elite": {
        "pipelines": -1, "cvs": -1, "interviews": -1, "content": -1,
        "outreach": -1, "sales_calls": -1, "github_searches": -1,
        "workflows": -1, "market_reports": -1
    },
    "agency": {
        "pipelines": -1, "cvs": -1, "interviews": -1, "content": -1,
        "outreach": -1, "sales_calls": -1, "github_searches": -1,
        "workflows": -1, "market_reports": -1
    }
}

# =============================================================================
# STYLING
# =============================================================================

def apply_custom_css():
    st.markdown("""
    <style>
        /* Dark theme */
        .stApp {
            background-color: #1a1a1a;
        }
        
        /* Hide Streamlit branding */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        
        /* Custom header */
        .main-header {
            background: linear-gradient(135deg, #db2777 0%, #9333ea 100%);
            padding: 1rem 2rem;
            border-radius: 10px;
            margin-bottom: 1rem;
        }
        
        .main-header h1 {
            color: white;
            margin: 0;
            font-size: 1.8rem;
        }
        
        .main-header p {
            color: rgba(255,255,255,0.8);
            margin: 0;
        }
        
        /* Metric cards */
        .metric-card {
            background: #2d2d2d;
            border-radius: 10px;
            padding: 1rem;
            text-align: center;
        }
        
        .metric-value {
            font-size: 2rem;
            font-weight: bold;
            color: #db2777;
        }
        
        .metric-label {
            color: #888;
            font-size: 0.9rem;
        }
        
        /* Sidebar styling */
        .css-1d391kg {
            background-color: #1a1a1a;
        }
        
        /* Button styling */
        .stButton > button {
            border-radius: 8px;
            font-weight: 500;
        }
        
        /* Cards */
        .sharp-card {
            background: #2d2d2d;
            border-radius: 12px;
            padding: 1.5rem;
            margin-bottom: 1rem;
            border: 1px solid #3d3d3d;
        }
        
        /* Status badges */
        .badge-success { color: #22c55e; }
        .badge-warning { color: #f59e0b; }
        .badge-danger { color: #ef4444; }
        .badge-info { color: #3b82f6; }
        
        /* Top banner */
        .top-banner {
            background: #2d2d2d;
            padding: 0.5rem 1rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-radius: 8px;
            margin-bottom: 1rem;
        }
        
        .top-banner a {
            color: #db2777;
            text-decoration: none;
            margin-right: 1rem;
        }
    </style>
    """, unsafe_allow_html=True)


# =============================================================================
# DATABASE HELPERS (Supabase)
# =============================================================================

def get_supabase_client():
    """Get Supabase client - returns None if not configured."""
    try:
        from supabase import create_client
        url = os.environ.get("SUPABASE_URL")
        key = os.environ.get("SUPABASE_KEY") or os.environ.get("SUPABASE_SERVICE_KEY")
        if url and key:
            return create_client(url, key)
    except:
        pass
    return None


def db_query(table: str, filters: str = None, select: str = "*", order: str = None, limit: int = None) -> Dict:
    """Query database with filters."""
    client = get_supabase_client()
    if not client:
        return {"success": False, "error": "Database not configured", "data": []}
    
    try:
        query = client.table(table).select(select)
        
        if filters:
            # Parse simple filters like "user_id=eq.123&status=eq.active"
            for f in filters.split("&"):
                if "=eq." in f:
                    col, val = f.split("=eq.")
                    query = query.eq(col, val)
                elif "=neq." in f:
                    col, val = f.split("=neq.")
                    query = query.neq(col, val)
                elif "=gte." in f:
                    col, val = f.split("=gte.")
                    query = query.gte(col, val)
                elif "=lte." in f:
                    col, val = f.split("=lte.")
                    query = query.lte(col, val)
        
        if order:
            col = order.replace(".desc", "").replace(".asc", "")
            desc = ".desc" in order
            query = query.order(col, desc=desc)
        
        if limit:
            query = query.limit(limit)
        
        result = query.execute()
        return {"success": True, "data": result.data}
    except Exception as e:
        return {"success": False, "error": str(e), "data": []}


def db_insert(table: str, data: Dict) -> Dict:
    """Insert record into database."""
    client = get_supabase_client()
    if not client:
        return {"success": False, "error": "Database not configured"}
    
    try:
        result = client.table(table).insert(data).execute()
        return {"success": True, "data": result.data}
    except Exception as e:
        return {"success": False, "error": str(e)}


def db_update(table: str, id: str, data: Dict) -> Dict:
    """Update record in database."""
    client = get_supabase_client()
    if not client:
        return {"success": False, "error": "Database not configured"}
    
    try:
        result = client.table(table).update(data).eq("id", id).execute()
        return {"success": True, "data": result.data}
    except Exception as e:
        return {"success": False, "error": str(e)}


def db_delete(table: str, id: str) -> Dict:
    """Delete record from database."""
    client = get_supabase_client()
    if not client:
        return {"success": False, "error": "Database not configured"}
    
    try:
        result = client.table(table).delete().eq("id", id).execute()
        return {"success": True}
    except Exception as e:
        return {"success": False, "error": str(e)}


# =============================================================================
# AI HELPERS (Claude)
# =============================================================================

def get_anthropic_client():
    """Get Anthropic client."""
    try:
        import anthropic
        api_key = os.environ.get("ANTHROPIC_API_KEY")
        if api_key:
            return anthropic.Anthropic(api_key=api_key)
    except:
        pass
    return None


def call_claude(prompt: str, system: str = None, max_tokens: int = 2000) -> Tuple[str, int]:
    """Call Claude API and return response + token count."""
    client = get_anthropic_client()
    if not client:
        return "Error: AI not configured. Please add ANTHROPIC_API_KEY.", 0
    
    try:
        messages = [{"role": "user", "content": prompt}]
        
        kwargs = {
            "model": "claude-sonnet-4-20250514",
            "max_tokens": max_tokens,
            "messages": messages
        }
        
        if system:
            kwargs["system"] = system
        
        response = client.messages.create(**kwargs)
        
        text = response.content[0].text
        tokens = response.usage.input_tokens + response.usage.output_tokens
        
        return text, tokens
    except Exception as e:
        return f"Error: {str(e)}", 0


# =============================================================================
# SESSION & AUTH
# =============================================================================

def init_session():
    """Initialize session state - DEMO MODE for GTM."""
    defaults = {
        "user_id": "demo_agency",
        "user_email": "demo@acmerecruiting.com",
        "user_name": "Acme Recruiting",
        "user_plan": "pro",
        "user_products": ["recruit", "sales", "content", "outreach", "intelligence"],
        "organization_id": "demo_org",
        "current_module": "dashboard",
        "authenticated": True,  # Demo mode - instant access
    }
    
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def check_limit(feature: str) -> Dict:
    """Check if user is within their plan limits."""
    plan = st.session_state.get("user_plan", "free")
    limits = TIER_LIMITS.get(plan, TIER_LIMITS["free"])
    limit = limits.get(feature, 0)
    
    if limit == -1:
        return {"allowed": True, "limit": "unlimited", "current": 0}
    
    # In production, would query actual usage
    current = 0
    
    return {
        "allowed": current < limit,
        "limit": limit,
        "current": current,
        "remaining": max(0, limit - current)
    }


def logout_user():
    """Log out - clear session."""
    for key in list(st.session_state.keys()):
        del st.session_state[key]


def authenticate_user(email: str, password: str) -> Tuple[bool, str]:
    """Authenticate user with Supabase."""
    client = get_supabase_client()
    
    if not client:
        return False, "Database not configured. Please contact support."
    
    try:
        # Supabase auth
        response = client.auth.sign_in_with_password({
            "email": email,
            "password": password
        })
        
        if response.user:
            # Get user profile
            profile = client.table("user_profiles").select("*").eq("id", response.user.id).single().execute()
            
            # Set session state
            st.session_state.user_id = response.user.id
            st.session_state.user_email = response.user.email
            st.session_state.user_name = profile.data.get("full_name", email.split("@")[0]) if profile.data else email.split("@")[0]
            st.session_state.user_plan = profile.data.get("plan", "free") if profile.data else "free"
            st.session_state.user_products = profile.data.get("products", []) if profile.data else []
            st.session_state.organization_id = profile.data.get("organization_id") if profile.data else None
            st.session_state.authenticated = True
            
            return True, "Success"
        else:
            return False, "Invalid credentials"
            
    except Exception as e:
        error_msg = str(e)
        if "Invalid login credentials" in error_msg:
            return False, "Invalid email or password"
        elif "Email not confirmed" in error_msg:
            return False, "Please verify your email first"
        else:
            return False, f"Login failed: {error_msg[:50]}"


def register_user(name: str, email: str, password: str) -> Tuple[bool, str]:
    """Register new user with Supabase."""
    client = get_supabase_client()
    
    if not client:
        return False, "Database not configured. Please contact support."
    
    try:
        # Create auth user
        response = client.auth.sign_up({
            "email": email,
            "password": password,
            "options": {
                "data": {
                    "full_name": name
                }
            }
        })
        
        if response.user:
            # Create profile (might be done by trigger, but ensure it exists)
            try:
                client.table("user_profiles").upsert({
                    "id": response.user.id,
                    "email": email,
                    "full_name": name,
                    "plan": "free",
                    "products": [],
                    "created_at": datetime.utcnow().isoformat()
                }).execute()
            except:
                pass  # Profile might be created by database trigger
            
            return True, "Success"
        else:
            return False, "Registration failed"
            
    except Exception as e:
        error_msg = str(e)
        if "already registered" in error_msg.lower():
            return False, "Email already registered. Try logging in."
        else:
            return False, f"Registration failed: {error_msg[:50]}"


def enable_demo_mode():
    """Enable demo mode for exploration."""
    st.session_state.user_id = "demo_user"
    st.session_state.user_email = "demo@sharphuman.com"
    st.session_state.user_name = "Demo User"
    st.session_state.user_plan = "pro"
    st.session_state.user_products = ["recruit", "sales", "content", "outreach"]
    st.session_state.organization_id = None
    st.session_state.authenticated = True
    st.session_state.demo_mode = True


def logout_user():
    """Log out current user."""
    client = get_supabase_client()
    
    if client:
        try:
            client.auth.sign_out()
        except:
            pass
    
    # Clear session
    for key in list(st.session_state.keys()):
        del st.session_state[key]


def check_limit(feature: str) -> Dict:
    """Check if user is within their plan limits."""
    plan = st.session_state.get("user_plan", "free")
    limits = TIER_LIMITS.get(plan, TIER_LIMITS["free"])
    limit = limits.get(feature, 0)
    
    if limit == -1:
        return {"allowed": True, "limit": "unlimited", "current": 0}
    
    # In production, would query actual usage
    current = 0
    
    return {
        "allowed": current < limit,
        "limit": limit,
        "current": current,
        "remaining": max(0, limit - current)
    }


# =============================================================================
# UI COMPONENTS
# =============================================================================

def render_header(title: str, subtitle: str = "", icon: str = ""):
    """Render page header."""
    st.markdown(f"""
    <div class="main-header">
        <h1>{icon} {title}</h1>
        <p>{subtitle}</p>
    </div>
    """, unsafe_allow_html=True)


def render_metric_row(metrics: List[Dict]):
    """Render a row of metrics."""
    cols = st.columns(len(metrics))
    for i, m in enumerate(metrics):
        with cols[i]:
            st.metric(
                label=m.get("label", ""),
                value=m.get("value", ""),
                delta=m.get("delta"),
                help=m.get("help")
            )


def success_message(text: str):
    st.success(text)


def error_message(text: str):
    st.error(text)


def warning_message(text: str):
    st.warning(text)


def info_message(text: str):
    st.info(text)


def loading_spinner(text: str = "Loading..."):
    return st.spinner(text)


def empty_state(message: str, button_text: str = None, on_click=None):
    """Show empty state with optional action button."""
    st.markdown(f"""
    <div style="text-align: center; padding: 3rem; color: #666;">
        <p style="font-size: 1.2rem;">{message}</p>
    </div>
    """, unsafe_allow_html=True)
    
    if button_text:
        col1, col2, col3 = st.columns([1, 1, 1])
        with col2:
            if st.button(button_text, type="primary", use_container_width=True):
                if on_click:
                    on_click()


def upgrade_prompt(feature: str, current_plan: str):
    """Show upgrade prompt when limit reached."""
    st.warning(f"You've reached your {feature} limit on the {current_plan.title()} plan.")
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("🚀 Upgrade Your Plan", type="primary", use_container_width=True):
            st.session_state.current_module = "settings"
            st.rerun()


# =============================================================================
# SIDEBAR NAVIGATION
# =============================================================================

def render_sidebar():
    """Render sidebar with navigation."""
    with st.sidebar:
        # Logo/Brand
        st.markdown("""
        <div style="text-align: center; padding: 1rem 0;">
            <h1 style="color: #db2777; margin: 0;">⚡ Sharp</h1>
            <p style="color: #666; margin: 0; font-size: 0.9rem;">Recruiter</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.divider()
        
        # User info
        user_name = st.session_state.get("user_name", "User")
        user_plan = st.session_state.get("user_plan", "free")
        
        st.markdown(f"**{user_name}**")
        plan_color = "green" if user_plan in ["elite", "agency"] else "blue" if user_plan == "pro" else "orange"
        st.markdown(f":{plan_color}[{user_plan.upper()} Plan]")
        
        st.divider()
        
        # Navigation
        st.markdown("### 📊 Overview")
        if st.button("🏠 Dashboard", use_container_width=True, 
                    type="primary" if st.session_state.current_module == "dashboard" else "secondary"):
            st.session_state.current_module = "dashboard"
            st.rerun()
        
        if st.button("💰 Revenue", use_container_width=True,
                    type="primary" if st.session_state.current_module == "revenue" else "secondary"):
            st.session_state.current_module = "revenue"
            st.rerun()
        
        st.markdown("### 📋 Recruit")
        if st.button("📁 Pipelines", use_container_width=True,
                    type="primary" if st.session_state.current_module == "pipelines" else "secondary"):
            st.session_state.current_module = "pipelines"
            st.rerun()
        
        if st.button("📄 Screen CVs", use_container_width=True,
                    type="primary" if st.session_state.current_module == "screen" else "secondary"):
            st.session_state.current_module = "screen"
            st.rerun()
        
        if st.button("🎤 Interview", use_container_width=True,
                    type="primary" if st.session_state.current_module == "interview" else "secondary"):
            st.session_state.current_module = "interview"
            st.rerun()
        
        st.markdown("### 💼 Sales")
        if st.button("🏢 Clients", use_container_width=True,
                    type="primary" if st.session_state.current_module == "clients" else "secondary"):
            st.session_state.current_module = "clients"
            st.rerun()
        
        if st.button("💵 Deals", use_container_width=True,
                    type="primary" if st.session_state.current_module == "deals" else "secondary"):
            st.session_state.current_module = "deals"
            st.rerun()
        
        if st.button("📞 Call Analyzer", use_container_width=True,
                    type="primary" if st.session_state.current_module == "calls" else "secondary"):
            st.session_state.current_module = "calls"
            st.rerun()
        
        st.markdown("### ✨ Create")
        if st.button("✍️ Content", use_container_width=True,
                    type="primary" if st.session_state.current_module == "content" else "secondary"):
            st.session_state.current_module = "content"
            st.rerun()
        
        if st.button("📧 Outreach", use_container_width=True,
                    type="primary" if st.session_state.current_module == "outreach" else "secondary"):
            st.session_state.current_module = "outreach"
            st.rerun()
        
        st.markdown("### 🧠 Intelligence")
        if st.button("🤖 AI Assistant", use_container_width=True,
                    type="primary" if st.session_state.current_module == "ai" else "secondary"):
            st.session_state.current_module = "ai"
            st.rerun()
        
        if st.button("📊 Market Intel", use_container_width=True,
                    type="primary" if st.session_state.current_module == "market" else "secondary"):
            st.session_state.current_module = "market"
            st.rerun()
        
        st.markdown("### ⚡ Automate")
        if st.button("🔄 Workflows", use_container_width=True,
                    type="primary" if st.session_state.current_module == "workflows" else "secondary"):
            st.session_state.current_module = "workflows"
            st.rerun()
        
        st.divider()
        
        if st.button("⚙️ Settings", use_container_width=True,
                    type="primary" if st.session_state.current_module == "settings" else "secondary"):
            st.session_state.current_module = "settings"
            st.rerun()
        
        # Demo mode indicator
        if st.session_state.get("demo_mode"):
            st.markdown("---")
            st.markdown("<small style='color: #f59e0b;'>🎮 Demo Mode</small>", unsafe_allow_html=True)
        
        # Logout button
        st.markdown("---")
        if st.button("🚪 Logout", use_container_width=True):
            logout_user()
            st.rerun()
        
        # Footer
        st.markdown("---")
        st.markdown(f"<small style='color: #666;'>v{APP_CONFIG['version']} • {APP_CONFIG['tagline']}</small>", 
                   unsafe_allow_html=True)


# =============================================================================
# MODULE: DASHBOARD
# =============================================================================

def render_dashboard():
    """Main dashboard with overview metrics."""
    render_header("Dashboard", "Your recruiting command center", "🏠")
    
    user_id = st.session_state.get("user_id")
    
    # Top metrics - Realistic agency numbers
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Revenue MTD", "$127,500", delta="+23% vs last month", help="3 placements closed this month")
    
    with col2:
        st.metric("Active Roles", "12", delta="+3 new this week")
    
    with col3:
        st.metric("Candidates", "156", delta="+24 this week")
    
    with col4:
        st.metric("Placements YTD", "18", delta="$892K billed")
    
    st.divider()
    
    # Two column layout
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 🎯 Today's Priorities")
        
        priorities = [
            {"icon": "🔴", "task": "Send 3 candidates to Stripe for Senior SRE ($220K)", "due": "Overdue", "value": "$44K fee"},
            {"icon": "🔴", "task": "Prep Marcus Williams for Coinbase final", "due": "Today 11am", "value": "$52K fee"},
            {"icon": "🟠", "task": "Follow up: Datadog decision on Lisa Park", "due": "Today 3pm", "value": "$38K fee"},
            {"icon": "🟠", "task": "Screen 8 new applicants for Figma roles", "due": "Today EOD", "value": ""},
            {"icon": "🟡", "task": "Send retainer proposal to Series B startup", "due": "Tomorrow", "value": "$15K/mo"},
        ]
        
        for p in priorities:
            with st.container(border=True):
                c1, c2, c3 = st.columns([3, 1, 1])
                with c1:
                    st.markdown(f"{p['icon']} {p['task']}")
                with c2:
                    st.caption(p['due'])
                with c3:
                    if p['value']:
                        st.caption(f"**{p['value']}**")
        
        # Hot candidates
        st.markdown("### 🔥 Hot Candidates")
        hot_candidates = [
            {"name": "Marcus Williams", "role": "Staff Engineer", "stage": "Final Round", "company": "Coinbase", "fee": "$52K"},
            {"name": "Lisa Park", "role": "Engineering Manager", "stage": "Offer Expected", "company": "Datadog", "fee": "$38K"},
            {"name": "James O'Connor", "role": "Principal SRE", "stage": "Client Interview", "company": "Stripe", "fee": "$44K"},
        ]
        
        for c in hot_candidates:
            with st.container(border=True):
                col_a, col_b = st.columns([3, 1])
                with col_a:
                    st.markdown(f"**{c['name']}** → {c['company']}")
                    st.caption(f"{c['role']} • {c['stage']}")
                with col_b:
                    st.markdown(f"**{c['fee']}**")
    
    with col2:
        st.markdown("### ⚠️ Alerts")
        
        alerts = [
            {"type": "error", "message": "🚨 Coinbase offer expires TOMORROW - Marcus needs to sign"},
            {"type": "warning", "message": "⏰ Datadog: 5 days since Lisa's final - follow up NOW"},
            {"type": "warning", "message": "📉 Figma pipeline low - only 2 qualified candidates"},
            {"type": "info", "message": "💰 $28K invoice to Ramp - 30 days overdue"},
        ]
        
        for a in alerts:
            if a["type"] == "error":
                st.error(a["message"])
            elif a["type"] == "warning":
                st.warning(a["message"])
            else:
                st.info(a["message"])
        
        st.markdown("### 📊 Pipeline by Client")
        
        pipeline_data = [
            {"client": "Stripe (3 roles)", "sourced": 15, "screen": 8, "interview": 4, "offer": 1},
            {"client": "Coinbase (2 roles)", "sourced": 12, "screen": 5, "interview": 2, "offer": 1},
            {"client": "Datadog (2 roles)", "sourced": 18, "screen": 6, "interview": 3, "offer": 1},
            {"client": "Figma (3 roles)", "sourced": 8, "screen": 2, "interview": 0, "offer": 0},
            {"client": "Ramp (2 roles)", "sourced": 22, "screen": 9, "interview": 4, "offer": 0},
        ]
        
        for p in pipeline_data:
            st.markdown(f"**{p['client']}**")
            cols = st.columns(4)
            cols[0].caption(f"📥 {p['sourced']}")
            cols[1].caption(f"📋 {p['screen']}")
            cols[2].caption(f"🎤 {p['interview']}")
            cols[3].caption(f"✅ {p['offer']}")
        
        # Revenue forecast
        st.markdown("### 💰 Revenue Forecast")
        st.markdown("**This Month**")
        
        forecast = [
            {"status": "✅ Closed", "amount": "$127,500"},
            {"status": "🎯 Likely (>75%)", "amount": "$134,000"},
            {"status": "📊 Pipeline (25-75%)", "amount": "$89,000"},
        ]
        
        for f in forecast:
            col_a, col_b = st.columns([2, 1])
            with col_a:
                st.markdown(f"{f['status']}")
            with col_b:
                st.markdown(f"**{f['amount']}**")
    
    # Recent activity
    st.divider()
    st.markdown("### 🕐 Recent Activity")
    
    activities = [
        {"time": "32 min ago", "action": "Stripe requested 2 more SRE candidates by Friday", "icon": "📧"},
        {"time": "2 hours ago", "action": "Marcus Williams completed Coinbase final - strong positive feedback", "icon": "✅"},
        {"time": "3 hours ago", "action": "Screened 5 candidates for Figma Staff Designer role", "icon": "📋"},
        {"time": "Yesterday", "action": "Lisa Park final round at Datadog - hiring manager loved her", "icon": "⭐"},
        {"time": "Yesterday", "action": "New role: Ramp needs VP Engineering ($400K) - $80K fee", "icon": "💼"},
        {"time": "2 days ago", "action": "Closed: Sarah Chen started at Plaid - $42K fee invoiced", "icon": "🎉"},
    ]
    
    col1, col2 = st.columns(2)
    for i, act in enumerate(activities):
        with col1 if i % 2 == 0 else col2:
            st.markdown(f"{act['icon']} **{act['time']}** - {act['action']}")


# =============================================================================
# MODULE: REVENUE
# =============================================================================

def render_revenue():
    """Revenue dashboard with placements and financials."""
    render_header("Revenue", "Track your earnings", "💰")
    
    user_id = st.session_state.get("user_id")
    
    # Period selector
    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        period = st.selectbox("Period", ["This Month", "This Quarter", "This Year"])
    
    # Metrics
    st.markdown("### 📊 Revenue Overview")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Revenue", "$127,500")
    with col2:
        st.metric("Paid", "$95,000", delta="75%")
    with col3:
        st.metric("Pending", "$32,500")
    with col4:
        st.metric("Placements", "8")
    
    # Goals
    st.markdown("### 🎯 Goal Progress")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("**Monthly Goal**")
        st.progress(0.95)
        st.caption("$47,500 / $50,000 (95%)")
    
    with col2:
        st.markdown("**Quarterly Goal**")
        st.progress(0.85)
        st.caption("$127,500 / $150,000 (85%)")
    
    with col3:
        st.markdown("**Yearly Goal**")
        st.progress(0.85)
        st.caption("$425,000 / $500,000 (85%)")
    
    # Tabs
    tab_placements, tab_pipeline, tab_invoices = st.tabs([
        "📋 Placements", "🎯 Pipeline", "📄 Invoices"
    ])
    
    with tab_placements:
        st.subheader("Recent Placements")
        
        if st.button("➕ Add Placement", type="primary"):
            st.session_state.show_add_placement = True
        
        placements = [
            {"candidate": "Sarah Chen", "role": "Senior React Dev", "client": "TechCorp", 
             "fee": 22500, "status": "paid", "date": "Dec 15"},
            {"candidate": "Mike Johnson", "role": "Backend Engineer", "client": "StartupXYZ",
             "fee": 18000, "status": "invoiced", "date": "Dec 10"},
            {"candidate": "Alex Rivera", "role": "DevOps Lead", "client": "FinanceCo",
             "fee": 25000, "status": "paid", "date": "Dec 1"},
        ]
        
        for p in placements:
            with st.container(border=True):
                c1, c2, c3, c4 = st.columns([3, 2, 1, 1])
                with c1:
                    st.markdown(f"**{p['candidate']}**")
                    st.caption(f"{p['role']} at {p['client']}")
                with c2:
                    st.markdown(f"**${p['fee']:,}**")
                with c3:
                    status_color = "green" if p['status'] == 'paid' else "orange"
                    st.markdown(f":{status_color}[{p['status'].title()}]")
                with c4:
                    st.caption(p['date'])
    
    with tab_pipeline:
        st.subheader("Revenue Pipeline")
        
        deals = [
            {"name": "TechCorp Q1", "value": 45000, "prob": 80, "close": "Jan 15"},
            {"name": "BigCo Enterprise", "value": 75000, "prob": 60, "close": "Jan 30"},
            {"name": "StartupXYZ Expansion", "value": 30000, "prob": 40, "close": "Feb 15"},
        ]
        
        total = sum(d['value'] for d in deals)
        weighted = sum(d['value'] * d['prob'] / 100 for d in deals)
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Pipeline Value", f"${total:,}")
        with col2:
            st.metric("Weighted Value", f"${weighted:,.0f}")
        
        for d in deals:
            with st.container(border=True):
                c1, c2, c3 = st.columns([3, 1, 1])
                with c1:
                    st.markdown(f"**{d['name']}**")
                with c2:
                    st.markdown(f"${d['value']:,} ({d['prob']}%)")
                with c3:
                    st.caption(f"Close: {d['close']}")
    
    with tab_invoices:
        st.subheader("Invoices")
        st.info("Invoice management coming soon!")


# =============================================================================
# MODULE: PIPELINES
# =============================================================================

def render_pipelines():
    """Pipeline/Kanban view for candidates."""
    render_header("Pipelines", "Manage your candidate pipelines", "📁")
    
    # Pipeline selector
    col1, col2 = st.columns([3, 1])
    
    with col1:
        pipeline = st.selectbox("Select Pipeline", [
            "Senior React Developer - TechCorp",
            "Backend Engineer - StartupXYZ",
            "DevOps Lead - FinanceCo",
            "➕ Create New Pipeline"
        ])
    
    with col2:
        if st.button("➕ Add Candidate", type="primary", use_container_width=True):
            st.info("Add candidate modal coming soon!")
    
    if pipeline == "➕ Create New Pipeline":
        st.subheader("Create New Pipeline")
        with st.form("new_pipeline"):
            title = st.text_input("Job Title")
            company = st.text_input("Company")
            
            col1, col2 = st.columns(2)
            with col1:
                location = st.text_input("Location")
            with col2:
                salary = st.text_input("Salary Range")
            
            if st.form_submit_button("Create Pipeline", type="primary"):
                success_message("Pipeline created!")
        return
    
    # Kanban columns
    st.divider()
    
    stages = ["Sourced", "Screening", "Interview", "Offer", "Hired"]
    
    # Demo candidates
    candidates = {
        "Sourced": [
            {"name": "Jordan Lee", "score": None, "days": 1},
            {"name": "Casey Kim", "score": None, "days": 2},
        ],
        "Screening": [
            {"name": "Taylor Smith", "score": 72, "days": 3},
        ],
        "Interview": [
            {"name": "Sarah Chen", "score": 92, "days": 5},
            {"name": "Alex Rivera", "score": 78, "days": 4},
        ],
        "Offer": [
            {"name": "Mike Johnson", "score": 85, "days": 8},
        ],
        "Hired": []
    }
    
    cols = st.columns(5)
    
    for i, stage in enumerate(stages):
        with cols[i]:
            stage_candidates = candidates.get(stage, [])
            st.markdown(f"**{stage}** ({len(stage_candidates)})")
            
            for c in stage_candidates:
                with st.container(border=True):
                    st.markdown(f"**{c['name']}**")
                    if c['score']:
                        score_color = "green" if c['score'] >= 80 else "orange" if c['score'] >= 60 else "red"
                        st.markdown(f"Score: :{score_color}[{c['score']}]")
                    st.caption(f"{c['days']}d in stage")


# =============================================================================
# MODULE: CV SCREENING
# =============================================================================

def render_screen():
    """AI-powered CV screening."""
    render_header("Screen CVs", "AI-powered resume screening", "📄")
    
    # Check limits
    limit_check = check_limit("cvs")
    if not limit_check["allowed"]:
        upgrade_prompt("CV screenings", st.session_state.get("user_plan", "free"))
        return
    
    tab_screen, tab_history = st.tabs(["🔍 Screen", "📋 History"])
    
    with tab_screen:
        st.subheader("Upload CVs for Screening")
        
        # Job context
        col1, col2 = st.columns(2)
        with col1:
            pipeline = st.selectbox("Select Pipeline/Job", [
                "Senior React Developer - TechCorp",
                "Backend Engineer - StartupXYZ",
                "DevOps Lead - FinanceCo",
            ])
        
        with col2:
            screening_mode = st.selectbox("Screening Mode", [
                "Quick Scan (30 sec)",
                "Deep Analysis (2 min)",
                "Technical Assessment"
            ])
        
        # Upload
        uploaded_files = st.file_uploader(
            "Upload CVs (PDF, DOCX, TXT)",
            type=["pdf", "docx", "txt"],
            accept_multiple_files=True
        )
        
        if uploaded_files:
            st.markdown(f"**{len(uploaded_files)} file(s) ready for screening**")
            
            if st.button("🔍 Screen All", type="primary", use_container_width=True):
                with loading_spinner("Screening CVs..."):
                    # Demo results
                    st.session_state.screening_results = [
                        {"name": "candidate_1.pdf", "score": 87, "match": "Strong", 
                         "highlights": ["5 years React", "TypeScript expert", "Led team of 4"]},
                        {"name": "candidate_2.pdf", "score": 65, "match": "Moderate",
                         "highlights": ["3 years experience", "Some React", "Needs growth"]},
                    ]
                st.rerun()
        
        # Results
        if st.session_state.get("screening_results"):
            st.divider()
            st.subheader("Screening Results")
            
            for r in st.session_state.screening_results:
                with st.container(border=True):
                    c1, c2, c3 = st.columns([2, 1, 2])
                    
                    with c1:
                        st.markdown(f"**{r['name']}**")
                    
                    with c2:
                        score_color = "green" if r['score'] >= 80 else "orange" if r['score'] >= 60 else "red"
                        st.markdown(f"Score: :{score_color}[**{r['score']}/100**]")
                        st.caption(r['match'])
                    
                    with c3:
                        for h in r['highlights']:
                            st.markdown(f"• {h}")
    
    with tab_history:
        st.subheader("Screening History")
        st.info("Recent screenings will appear here")


# =============================================================================
# MODULE: INTERVIEW
# =============================================================================

def render_interview():
    """Interview analysis and question generation."""
    render_header("Interview", "AI interview coaching", "🎤")
    
    tab_coach, tab_questions, tab_history = st.tabs([
        "🎯 AI Coach", "❓ Question Generator", "📋 History"
    ])
    
    with tab_coach:
        st.subheader("Interview Coach")
        st.caption("Paste an interview transcript for AI analysis")
        
        col1, col2 = st.columns(2)
        with col1:
            interview_type = st.selectbox("Interview Type", [
                "Phone Screen", "Technical", "Behavioral", "Culture Fit", "Final Round"
            ])
        with col2:
            candidate = st.text_input("Candidate Name", placeholder="e.g., Sarah Chen")
        
        transcript = st.text_area(
            "Interview Transcript",
            height=250,
            placeholder="Paste the interview transcript here..."
        )
        
        if st.button("🎯 Analyze Interview", type="primary", use_container_width=True):
            if not transcript or len(transcript) < 100:
                error_message("Please provide a longer transcript")
            else:
                with loading_spinner("Analyzing interview..."):
                    # Demo result
                    st.session_state.interview_result = {
                        "overall_score": 85,
                        "communication_score": 88,
                        "technical_score": 82,
                        "culture_fit_score": 90,
                        "recommendation": "Strong Hire",
                        "strengths": ["Excellent communication", "Strong technical skills", "Good culture fit"],
                        "concerns": ["Could improve on system design depth"],
                        "follow_ups": ["Ask about scaling experience", "Discuss team leadership"]
                    }
                st.rerun()
        
        if st.session_state.get("interview_result"):
            r = st.session_state.interview_result
            
            st.divider()
            st.subheader("Analysis Results")
            
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Overall", f"{r['overall_score']}/100")
            with col2:
                st.metric("Communication", f"{r['communication_score']}/100")
            with col3:
                st.metric("Technical", f"{r['technical_score']}/100")
            with col4:
                st.metric("Culture Fit", f"{r['culture_fit_score']}/100")
            
            rec_color = "green" if "Hire" in r['recommendation'] else "orange"
            st.markdown(f"**Recommendation:** :{rec_color}[{r['recommendation']}]")
            
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("**✅ Strengths:**")
                for s in r['strengths']:
                    st.markdown(f"• {s}")
            with col2:
                st.markdown("**⚠️ Concerns:**")
                for c in r['concerns']:
                    st.markdown(f"• {c}")
    
    with tab_questions:
        st.subheader("Generate Interview Questions")
        
        col1, col2 = st.columns(2)
        with col1:
            role = st.text_input("Role", placeholder="e.g., Senior Backend Engineer")
            question_type = st.selectbox("Question Type", [
                "Technical", "Behavioral", "System Design", "Leadership"
            ])
        with col2:
            num_questions = st.slider("Number of Questions", 3, 15, 7)
            focus_areas = st.text_area("Focus Areas", placeholder="e.g., Python, AWS, Team leadership")
        
        if st.button("❓ Generate Questions", type="primary", use_container_width=True):
            with loading_spinner("Generating questions..."):
                # Demo questions
                st.session_state.generated_questions = """
**1. Tell me about a time you had to optimize a slow database query. What was your approach?**
- Assesses: Problem-solving, technical depth
- Good answer: Specific example with metrics

**2. How would you design a rate limiter for our API?**
- Assesses: System design thinking
- Good answer: Discusses algorithms, trade-offs

**3. Describe a situation where you disagreed with a technical decision. How did you handle it?**
- Assesses: Communication, collaboration
- Good answer: Shows diplomacy and outcome focus
"""
            st.rerun()
        
        if st.session_state.get("generated_questions"):
            st.divider()
            st.markdown(st.session_state.generated_questions)
    
    with tab_history:
        st.subheader("Interview History")
        st.info("Past interviews will appear here")


# =============================================================================
# MODULE: CLIENTS (CRM)
# =============================================================================

def render_clients():
    """Client CRM with health scoring."""
    render_header("Clients", "Manage client relationships", "🏢")
    
    # Check access
    if "sales" not in st.session_state.get("user_products", []):
        st.warning("Client CRM requires a Pro or Elite plan.")
        return
    
    tab_all, tab_health, tab_add = st.tabs(["👥 All Clients", "💚 Client Health", "➕ Add Client"])
    
    with tab_all:
        # Search and filter
        col1, col2 = st.columns([3, 1])
        with col1:
            search = st.text_input("🔍 Search clients", placeholder="Company name...")
        with col2:
            filter_type = st.selectbox("Type", ["All", "Client", "Prospect", "Partner"])
        
        # Client list
        clients = [
            {"name": "TechCorp Industries", "type": "Client", "health": 92, "ltv": 125000, "contacts": 3},
            {"name": "BigCo Financial", "type": "Client", "health": 58, "ltv": 200000, "contacts": 2},
            {"name": "StartupXYZ", "type": "Client", "health": 78, "ltv": 45000, "contacts": 1},
            {"name": "NewCo Tech", "type": "Prospect", "health": None, "ltv": 0, "contacts": 1},
        ]
        
        for c in clients:
            with st.container(border=True):
                col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
                
                with col1:
                    st.markdown(f"**{c['name']}**")
                    st.caption(c['type'])
                
                with col2:
                    if c['health']:
                        health_color = "green" if c['health'] >= 80 else "orange" if c['health'] >= 60 else "red"
                        st.markdown(f"Health: :{health_color}[{c['health']}]")
                    else:
                        st.caption("No score")
                
                with col3:
                    st.markdown(f"${c['ltv']:,}")
                    st.caption("LTV")
                
                with col4:
                    if st.button("View", key=f"client_{c['name']}", use_container_width=True):
                        st.info("Client detail view coming soon!")
    
    with tab_health:
        st.subheader("Client Health Dashboard")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("🟢 Healthy", "3")
        with col2:
            st.metric("🟡 Needs Attention", "1")
        with col3:
            st.metric("🔴 At Risk", "0")
        
        st.warning("⚠️ BigCo Financial - No contact in 21 days. Consider re-engagement.")
    
    with tab_add:
        st.subheader("Add New Client")
        
        with st.form("add_client"):
            col1, col2 = st.columns(2)
            with col1:
                company_name = st.text_input("Company Name *")
                website = st.text_input("Website")
                industry = st.selectbox("Industry", ["Technology", "Finance", "Healthcare", "Retail", "Other"])
            with col2:
                contact_name = st.text_input("Primary Contact")
                contact_email = st.text_input("Contact Email")
                relationship = st.selectbox("Relationship", ["Prospect", "Client", "Partner"])
            
            notes = st.text_area("Notes")
            
            if st.form_submit_button("Add Client", type="primary"):
                if company_name:
                    success_message(f"Added {company_name}!")
                else:
                    error_message("Company name is required")


# =============================================================================
# MODULE: DEALS
# =============================================================================

def render_deals():
    """Sales deals pipeline."""
    render_header("Deals", "Track your sales pipeline", "💵")
    
    # Check access
    if "sales" not in st.session_state.get("user_products", []):
        st.warning("Deal tracking requires a Pro or Elite plan.")
        return
    
    # Metrics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Pipeline Value", "$285,000")
    with col2:
        st.metric("Weighted", "$142,500")
    with col3:
        st.metric("Active Deals", "6")
    with col4:
        st.metric("Avg Deal Size", "$47,500")
    
    st.divider()
    
    # Deal stages as columns
    stages = ["Lead", "Qualified", "Proposal", "Negotiation", "Closed Won"]
    
    deals = {
        "Lead": [{"name": "NewCo Tech", "value": 25000}],
        "Qualified": [{"name": "RetailMax", "value": 35000}],
        "Proposal": [{"name": "BigCo Enterprise", "value": 75000}],
        "Negotiation": [{"name": "TechCorp Q1", "value": 45000}],
        "Closed Won": [{"name": "StartupXYZ", "value": 30000}],
    }
    
    cols = st.columns(5)
    
    for i, stage in enumerate(stages):
        with cols[i]:
            stage_deals = deals.get(stage, [])
            stage_value = sum(d['value'] for d in stage_deals)
            
            st.markdown(f"**{stage}**")
            st.caption(f"${stage_value:,}")
            
            for d in stage_deals:
                with st.container(border=True):
                    st.markdown(f"**{d['name']}**")
                    st.caption(f"${d['value']:,}")


# =============================================================================
# MODULE: CALL ANALYZER
# =============================================================================

def render_calls():
    """Sales call analysis."""
    render_header("Call Analyzer", "AI-powered call coaching", "📞")
    
    # Check access
    if "sales" not in st.session_state.get("user_products", []):
        st.warning("Call Analyzer requires a Pro or Elite plan.")
        return
    
    tab_analyze, tab_progress, tab_history = st.tabs([
        "🎯 Analyze Call", "📈 Progress", "📋 History"
    ])
    
    with tab_analyze:
        st.subheader("Analyze Sales Call")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            call_type = st.selectbox("Call Type", ["Discovery", "Demo", "Follow-up", "Negotiation", "Closing"])
            sales_rep = st.text_input("Sales Rep", placeholder="Your name")
        with col2:
            prospect = st.text_input("Prospect", placeholder="Company/person name")
            deal_size = st.text_input("Deal Size", placeholder="e.g., $50,000")
        with col3:
            deal_stage = st.selectbox("Deal Stage", ["Lead", "Qualified", "Proposal", "Negotiation"])
            call_date = st.date_input("Call Date")
        
        transcript = st.text_area("Call Transcript", height=200, placeholder="Paste the call transcript...")
        
        if st.button("🎯 Analyze Call", type="primary", use_container_width=True):
            if not transcript or len(transcript) < 100:
                error_message("Please provide a longer transcript")
            else:
                with loading_spinner("Analyzing call..."):
                    st.session_state.call_result = {
                        "overall_score": 78,
                        "discovery_score": 82,
                        "objection_handling": 75,
                        "closing_score": 72,
                        "deal_likelihood": "Medium",
                        "strengths": ["Good rapport building", "Asked probing questions"],
                        "improvements": ["Could address budget objection earlier", "Stronger close needed"],
                        "coaching_tip": "Try the 'feel, felt, found' technique for objections"
                    }
                st.rerun()
        
        if st.session_state.get("call_result"):
            r = st.session_state.call_result
            
            st.divider()
            st.subheader("Call Analysis")
            
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Overall", f"{r['overall_score']}/100")
            with col2:
                st.metric("Discovery", f"{r['discovery_score']}/100")
            with col3:
                st.metric("Objections", f"{r['objection_handling']}/100")
            with col4:
                st.metric("Closing", f"{r['closing_score']}/100")
            
            likelihood_color = "green" if r['deal_likelihood'] == "High" else "orange" if r['deal_likelihood'] == "Medium" else "red"
            st.markdown(f"**Deal Likelihood:** :{likelihood_color}[{r['deal_likelihood']}]")
            
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("**✅ Strengths:**")
                for s in r['strengths']:
                    st.markdown(f"• {s}")
            with col2:
                st.markdown("**📈 Improvements:**")
                for i in r['improvements']:
                    st.markdown(f"• {i}")
            
            st.info(f"💡 **Coaching Tip:** {r['coaching_tip']}")
    
    with tab_progress:
        st.subheader("Your Progress Over Time")
        st.info("Track improvement across multiple calls. Coming soon!")
    
    with tab_history:
        st.subheader("Call History")
        st.info("Past call analyses will appear here.")


# =============================================================================
# MODULE: CONTENT
# =============================================================================

def render_content():
    """AI content generation with Ghost publishing."""
    render_header("Content", "AI-powered content creation", "✍️")
    
    tab_create, tab_library, tab_ghost = st.tabs([
        "✨ Create", "📚 Library", "👻 Ghost"
    ])
    
    with tab_create:
        st.subheader("Create Content")
        
        col1, col2 = st.columns(2)
        with col1:
            content_type = st.selectbox("Content Type", [
                "📋 Job Description",
                "💼 LinkedIn Post",
                "📝 Blog Post",
                "📧 Email Newsletter",
                "📢 Job Ad",
                "✉️ Outreach Message"
            ])
        with col2:
            tone = st.selectbox("Tone", ["Professional", "Casual", "Enthusiastic", "Thought Leadership"])
        
        prompt = st.text_area(
            "What do you want to write?",
            height=150,
            placeholder="Describe what you want to create..."
        )
        
        if st.button("✨ Generate Content", type="primary", use_container_width=True):
            if not prompt:
                error_message("Please describe what you want to write")
            else:
                with loading_spinner("Generating..."):
                    # Demo content
                    st.session_state.generated_content = """# Senior React Developer - TechCorp

We're looking for a **Senior React Developer** to join our growing engineering team.

## What You'll Do
- Build beautiful, performant user interfaces
- Collaborate with designers and backend engineers
- Mentor junior developers
- Shape our technical direction

## What We're Looking For
- 5+ years of React experience
- Strong TypeScript skills
- Experience with modern state management
- Passion for user experience

## Why TechCorp?
- Competitive salary ($180-220K)
- Fully remote
- Equity package
- Unlimited PTO

Ready to make an impact? Apply now!
"""
                st.rerun()
        
        if st.session_state.get("generated_content"):
            st.divider()
            st.subheader("Generated Content")
            
            edited = st.text_area("Edit as needed:", value=st.session_state.generated_content, height=300)
            
            col1, col2, col3 = st.columns(3)
            with col1:
                if st.button("📋 Copy", use_container_width=True):
                    st.code(edited)
            with col2:
                st.download_button("📥 Download", edited, "content.md", use_container_width=True)
            with col3:
                if st.button("🔄 Regenerate", use_container_width=True):
                    st.session_state.generated_content = None
                    st.rerun()
    
    with tab_library:
        st.subheader("Content Library")
        st.info("Your saved content will appear here.")
    
    with tab_ghost:
        st.subheader("Ghost Publishing")
        
        user_plan = st.session_state.get("user_plan", "free")
        if user_plan not in ["elite", "agency"]:
            st.warning("Ghost publishing requires an Elite plan.")
            if st.button("🚀 Upgrade to Elite"):
                st.session_state.current_module = "settings"
                st.rerun()
        else:
            st.info("Configure your Ghost API in Settings to publish directly to your blog.")


# =============================================================================
# MODULE: OUTREACH
# =============================================================================

def render_outreach():
    """Outreach templates and sequences."""
    render_header("Outreach", "Templates and sequences", "📧")
    
    tab_templates, tab_sequences, tab_generate = st.tabs([
        "📝 Templates", "🔄 Sequences", "✨ Generate"
    ])
    
    with tab_templates:
        st.subheader("Email Templates")
        
        if st.button("➕ New Template", type="primary"):
            st.session_state.show_new_template = True
        
        templates = [
            {"name": "Initial Outreach", "type": "Candidate", "used": 47},
            {"name": "Follow-up #1", "type": "Candidate", "used": 32},
            {"name": "Client Check-in", "type": "Client", "used": 15},
        ]
        
        for t in templates:
            with st.container(border=True):
                col1, col2, col3 = st.columns([3, 1, 1])
                with col1:
                    st.markdown(f"**{t['name']}**")
                    st.caption(t['type'])
                with col2:
                    st.caption(f"Used {t['used']}x")
                with col3:
                    if st.button("Edit", key=f"edit_{t['name']}", use_container_width=True):
                        st.info("Template editor coming soon!")
    
    with tab_sequences:
        st.subheader("Email Sequences")
        
        sequences = [
            {"name": "New Candidate Nurture", "steps": 5, "active": True},
            {"name": "Client Re-engagement", "steps": 3, "active": False},
        ]
        
        for s in sequences:
            with st.container(border=True):
                col1, col2, col3 = st.columns([3, 1, 1])
                with col1:
                    status = "🟢" if s['active'] else "⭕"
                    st.markdown(f"{status} **{s['name']}**")
                    st.caption(f"{s['steps']} steps")
                with col2:
                    st.caption("Active" if s['active'] else "Paused")
                with col3:
                    if st.button("Edit", key=f"seq_{s['name']}", use_container_width=True):
                        st.info("Sequence editor coming soon!")
        
        st.info("🚧 **Email automation (auto-send)** coming soon! For now, use sequences as templates.")
    
    with tab_generate:
        st.subheader("Generate Outreach")
        
        col1, col2 = st.columns(2)
        with col1:
            outreach_type = st.selectbox("Outreach Type", [
                "Candidate Intro",
                "Candidate Follow-up",
                "Client Cold Outreach",
                "Client Check-in"
            ])
        with col2:
            channel = st.selectbox("Channel", ["Email", "LinkedIn", "Text"])
        
        context = st.text_area("Context", placeholder="Who are you reaching out to? What's the goal?", height=100)
        
        if st.button("✨ Generate Message", type="primary", use_container_width=True):
            with loading_spinner("Generating..."):
                st.session_state.outreach_message = """Hi Sarah,

I came across your profile and was impressed by your React experience at CurrentCo. 

We're working with TechCorp on a Senior React Developer role that seems like a great fit for your background - fully remote, $180-220K, and a chance to lead their frontend architecture.

Would you be open to a quick chat this week to learn more?

Best,
[Your name]"""
            st.rerun()
        
        if st.session_state.get("outreach_message"):
            st.divider()
            st.text_area("Generated Message:", value=st.session_state.outreach_message, height=200)


# =============================================================================
# MODULE: AI ASSISTANT
# =============================================================================

def render_ai():
    """AI assistant chat interface."""
    render_header("Sharp AI", "Your AI recruiting assistant", "🤖")
    
    tab_chat, tab_briefing, tab_insights = st.tabs([
        "💬 Chat", "📋 Daily Briefing", "💡 Insights"
    ])
    
    with tab_chat:
        st.subheader("Ask Sharp Anything")
        
        # Quick actions
        st.markdown("**Quick Questions:**")
        col1, col2, col3, col4 = st.columns(4)
        
        quick_prompts = [
            ("📅 Today's priorities?", "What should I focus on today?"),
            ("💰 Revenue status?", "What's my revenue status this month?"),
            ("⚠️ Any risks?", "Are there any deals or candidates at risk?"),
            ("🔥 Hot candidates?", "Who are my hottest candidates right now?"),
        ]
        
        for i, (label, prompt) in enumerate(quick_prompts):
            with [col1, col2, col3, col4][i]:
                if st.button(label, use_container_width=True):
                    st.session_state.pending_ai_message = prompt
                    st.rerun()
        
        st.divider()
        
        # Chat history
        if "ai_messages" not in st.session_state:
            st.session_state.ai_messages = []
        
        for msg in st.session_state.ai_messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])
        
        # Handle pending message
        user_input = st.session_state.get("pending_ai_message")
        if user_input:
            st.session_state.pending_ai_message = None
        else:
            user_input = st.chat_input("Ask me anything...")
        
        if user_input:
            st.session_state.ai_messages.append({"role": "user", "content": user_input})
            
            with st.chat_message("user"):
                st.markdown(user_input)
            
            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    # Demo response
                    response = f"""Based on your current data, here's what I found:

**Today's Top Priorities:**
1. 🔴 Follow up with Jennifer at TechCorp - deal is $45K and hasn't been contacted in 5 days
2. 🟠 Mike Johnson's offer expires Friday - needs a check-in
3. 🟠 Prep Sarah Chen for her final round tomorrow at 2pm

**Revenue Status:**
- MTD: $47,500 / $50,000 (95% to goal!)
- 3 placements this month
- $142K weighted pipeline

**Risks to Watch:**
- BigCo relationship going cold (21 days no contact)
- SlowPay Inc has $15K overdue

Let me know if you need more detail on any of these!"""
                    
                    st.markdown(response)
                    st.session_state.ai_messages.append({"role": "assistant", "content": response})
    
    with tab_briefing:
        st.subheader("Daily Briefing")
        st.caption(f"**{date.today().strftime('%A, %B %d, %Y')}**")
        
        if st.button("📋 Generate Today's Briefing", type="primary", use_container_width=True):
            with loading_spinner("Preparing your briefing..."):
                st.session_state.daily_briefing = """## Good morning! Here's your briefing for today.

### 🎯 Priority Actions
- **Call Jennifer at TechCorp** - Deal going cold, last contact 5 days ago
- **Check in with Mike Johnson** - Offer expires Friday
- **Prep Sarah Chen** - Final round at TechCorp tomorrow 2pm

### 💰 Revenue Update
- **MTD Revenue:** $47,500 (95% to $50K goal)
- **Placements:** 3 this month
- **Pipeline:** $285K total, $142K weighted

### 👥 Candidates
- **Hot:** Sarah Chen (92 score, final round)
- **Offer out:** Mike Johnson (85 score, expires Friday)
- **New:** 3 applications need review

### ⚠️ Alerts
- BigCo Financial needs re-engagement (21 days cold)
- SlowPay Inc - $15K payment overdue

### 💡 Insight
Your discovery call scores have improved 15% this month. Great work on asking better probing questions!

---
*You've got this! 💪*
"""
            st.rerun()
        
        if st.session_state.get("daily_briefing"):
            st.markdown(st.session_state.daily_briefing)
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("📧 Email to Me", use_container_width=True):
                    st.info("Email delivery coming soon!")
            with col2:
                st.download_button("📥 Download", st.session_state.daily_briefing, "briefing.md", use_container_width=True)
    
    with tab_insights:
        st.subheader("AI Insights")
        
        insights = [
            {"type": "opportunity", "icon": "🎯", "title": "$120K in high-probability deals", 
             "detail": "3 deals with 70%+ probability. Focus on closing these this week."},
            {"type": "warning", "icon": "⚠️", "title": "2 deals going cold",
             "detail": "TechCorp and BigCo haven't been contacted in 5+ days."},
            {"type": "positive", "icon": "🎉", "title": "On track for monthly goal!",
             "detail": "At 95% of your $50K target with 6 days left."},
            {"type": "opportunity", "icon": "🔥", "title": "2 hot candidates",
             "detail": "Sarah Chen and Mike Johnson are ready for next steps."},
        ]
        
        for insight in insights:
            with st.container(border=True):
                st.markdown(f"### {insight['icon']} {insight['title']}")
                st.markdown(insight['detail'])


# =============================================================================
# MODULE: MARKET INTELLIGENCE
# =============================================================================

def render_market():
    """Market intelligence - salaries and trends."""
    render_header("Market Intel", "Salary data and trends", "📊")
    
    # Check access
    if st.session_state.get("user_plan") not in ["pro", "elite", "agency"]:
        st.warning("Market Intelligence requires a Pro or Elite plan.")
        if st.button("🚀 Upgrade to Unlock"):
            st.session_state.current_module = "settings"
        return
    
    tab_salary, tab_skills, tab_reports = st.tabs([
        "💰 Salary Benchmarks", "🔥 Skills Demand", "📄 Reports"
    ])
    
    with tab_salary:
        st.subheader("Salary Benchmarks")
        
        col1, col2 = st.columns(2)
        with col1:
            role = st.selectbox("Role", [
                "React Developer",
                "Backend Engineer",
                "DevOps Engineer",
                "Data Scientist",
                "Product Manager"
            ])
        with col2:
            location = st.selectbox("Location", [
                "San Francisco Bay Area",
                "New York City",
                "Seattle",
                "Austin",
                "Remote (US)"
            ])
        
        st.divider()
        
        # Demo salary data
        levels = {
            "Junior": {"min": 95000, "median": 115000, "max": 140000, "yoy": 5},
            "Mid": {"min": 130000, "median": 155000, "max": 185000, "yoy": 7},
            "Senior": {"min": 170000, "median": 200000, "max": 240000, "yoy": 8},
            "Staff": {"min": 210000, "median": 250000, "max": 300000, "yoy": 10},
        }
        
        for level, data in levels.items():
            with st.container(border=True):
                col1, col2, col3, col4 = st.columns([2, 1, 1, 1])
                with col1:
                    st.markdown(f"### {level}")
                with col2:
                    st.metric("Min", f"${data['min']:,}")
                with col3:
                    st.metric("Median", f"${data['median']:,}")
                with col4:
                    st.metric("Max", f"${data['max']:,}", delta=f"+{data['yoy']}% YoY")
    
    with tab_skills:
        st.subheader("Skills in Demand")
        
        skills = [
            {"skill": "TypeScript", "demand": 95, "trend": "🔥 Hot", "change": "+45%"},
            {"skill": "React", "demand": 92, "trend": "🔥 Hot", "change": "+15%"},
            {"skill": "Next.js", "demand": 88, "trend": "🔥 Hot", "change": "+55%"},
            {"skill": "Python", "demand": 90, "trend": "📈 Growing", "change": "+8%"},
            {"skill": "AWS", "demand": 87, "trend": "📈 Growing", "change": "+20%"},
            {"skill": "Kubernetes", "demand": 82, "trend": "🔥 Hot", "change": "+35%"},
        ]
        
        for s in skills:
            with st.container(border=True):
                col1, col2, col3, col4 = st.columns([2, 1, 1, 1])
                with col1:
                    st.markdown(f"**{s['skill']}**")
                with col2:
                    st.metric("Demand", f"{s['demand']}/100")
                with col3:
                    st.markdown(s['trend'])
                with col4:
                    st.markdown(f":green[{s['change']}]")
    
    with tab_reports:
        st.subheader("Market Reports")
        st.info("Generate custom reports for your clients. Coming soon!")


# =============================================================================
# MODULE: WORKFLOWS
# =============================================================================

def render_workflows():
    """Workflow automation."""
    render_header("Workflows", "Automate your recruiting", "🔄")
    
    # Check plan
    if st.session_state.get("user_plan") == "free":
        st.warning("Workflow automation requires a paid plan.")
        return
    
    tab_workflows, tab_runs, tab_templates = st.tabs([
        "⚡ My Workflows", "📊 Run History", "📦 Templates"
    ])
    
    with tab_workflows:
        st.subheader("Active Workflows")
        
        if st.button("➕ New Workflow", type="primary"):
            st.session_state.show_new_workflow = True
        
        workflows = [
            {"name": "New Candidate Nurture", "active": True, "runs": 47, "last": "2 hours ago"},
            {"name": "Interview Reminder", "active": True, "runs": 23, "last": "Yesterday"},
            {"name": "Deal Follow-up", "active": False, "runs": 12, "last": "1 week ago"},
        ]
        
        for w in workflows:
            with st.container(border=True):
                col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
                
                with col1:
                    status = "🟢" if w['active'] else "⭕"
                    st.markdown(f"{status} **{w['name']}**")
                
                with col2:
                    st.metric("Runs", w['runs'])
                
                with col3:
                    st.caption(f"Last: {w['last']}")
                
                with col4:
                    if w['active']:
                        if st.button("⏸️ Pause", key=f"pause_{w['name']}", use_container_width=True):
                            st.info("Workflow paused")
                    else:
                        if st.button("▶️ Enable", key=f"enable_{w['name']}", use_container_width=True):
                            st.info("Workflow enabled")
    
    with tab_runs:
        st.subheader("Run History")
        
        runs = [
            {"workflow": "New Candidate Nurture", "entity": "Sarah Chen", "status": "running", "step": 3},
            {"workflow": "New Candidate Nurture", "entity": "Mike Johnson", "status": "completed", "step": 5},
            {"workflow": "Interview Reminder", "entity": "Alex Rivera", "status": "running", "step": 2},
        ]
        
        for r in runs:
            status_icon = "🔄" if r['status'] == 'running' else "✅"
            with st.container(border=True):
                col1, col2, col3 = st.columns([3, 1, 1])
                with col1:
                    st.markdown(f"{status_icon} **{r['workflow']}**")
                    st.caption(f"For: {r['entity']}")
                with col2:
                    st.caption(f"Step {r['step']}")
                with col3:
                    st.caption(r['status'].title())
    
    with tab_templates:
        st.subheader("Workflow Templates")
        
        templates = [
            {"name": "New Candidate Nurture", "icon": "👋", "desc": "Welcome sequence for new candidates"},
            {"name": "Interview Reminder", "icon": "📅", "desc": "Send prep materials before interviews"},
            {"name": "Offer Follow-up", "icon": "💼", "desc": "Stay engaged during offer consideration"},
            {"name": "Deal Follow-up", "icon": "💰", "desc": "Keep deals moving forward"},
            {"name": "Client Check-in", "icon": "🤝", "desc": "Regular client touchpoints"},
            {"name": "Placement Anniversary", "icon": "🎂", "desc": "Celebrate with placed candidates"},
        ]
        
        cols = st.columns(2)
        for i, t in enumerate(templates):
            with cols[i % 2]:
                with st.container(border=True):
                    st.markdown(f"### {t['icon']} {t['name']}")
                    st.caption(t['desc'])
                    if st.button("➕ Use Template", key=f"template_{t['name']}", use_container_width=True):
                        success_message(f"Added: {t['name']}")


# =============================================================================
# MODULE: SETTINGS
# =============================================================================

def render_settings():
    """Settings and configuration."""
    render_header("Settings", "Configure your account", "⚙️")
    
    tab_account, tab_integrations, tab_billing = st.tabs([
        "👤 Account", "🔌 Integrations", "💳 Billing"
    ])
    
    with tab_account:
        st.subheader("Account Settings")
        
        with st.form("account_settings"):
            col1, col2 = st.columns(2)
            with col1:
                name = st.text_input("Name", value=st.session_state.get("user_name", ""))
                email = st.text_input("Email", value=st.session_state.get("user_email", ""))
            with col2:
                company = st.text_input("Company", placeholder="Your company name")
                timezone = st.selectbox("Timezone", ["America/New_York", "America/Los_Angeles", "UTC"])
            
            if st.form_submit_button("Save Changes", type="primary"):
                success_message("Settings saved!")
    
    with tab_integrations:
        st.subheader("Integrations")
        
        integrations = [
            {"name": "Ghost Blog", "desc": "Publish content to your Ghost blog", "connected": False, "elite": True},
            {"name": "GitHub", "desc": "Source developers from GitHub", "connected": False, "elite": False},
            {"name": "LinkedIn", "desc": "Import profiles and send messages", "connected": False, "elite": False},
            {"name": "Gmail", "desc": "Sync email communication", "connected": False, "elite": False},
            {"name": "Calendly", "desc": "Schedule interviews", "connected": False, "elite": False},
        ]
        
        for i in integrations:
            with st.container(border=True):
                col1, col2, col3 = st.columns([3, 1, 1])
                
                with col1:
                    st.markdown(f"**{i['name']}**")
                    st.caption(i['desc'])
                    if i['elite']:
                        st.caption("🌟 Elite feature")
                
                with col2:
                    if i['connected']:
                        st.markdown(":green[Connected]")
                    else:
                        st.caption("Not connected")
                
                with col3:
                    if i['connected']:
                        if st.button("Disconnect", key=f"disc_{i['name']}", use_container_width=True):
                            st.info("Disconnected")
                    else:
                        if st.button("Connect", key=f"conn_{i['name']}", use_container_width=True):
                            st.info("Connection flow coming soon!")
    
    with tab_billing:
        st.subheader("Billing & Plans")
        
        current_plan = st.session_state.get("user_plan", "free")
        
        st.markdown(f"**Current Plan:** {current_plan.upper()}")
        
        st.divider()
        
        plans = [
            {"name": "Free", "price": "$0", "features": ["2 pipelines", "10 CV screens/mo", "Basic features"]},
            {"name": "Solo", "price": "$49/mo", "features": ["10 pipelines", "100 CV screens/mo", "Workflows", "GitHub sourcing"]},
            {"name": "Pro", "price": "$99/mo", "features": ["Unlimited pipelines", "500 CV screens/mo", "Sales CRM", "Market intel", "Priority support"]},
            {"name": "Elite", "price": "$149/mo", "features": ["Everything in Pro", "Unlimited AI", "Ghost publishing", "API access", "Onboarding call"]},
        ]
        
        cols = st.columns(4)
        for i, plan in enumerate(plans):
            with cols[i]:
                with st.container(border=True):
                    st.markdown(f"### {plan['name']}")
                    st.markdown(f"**{plan['price']}**")
                    for f in plan['features']:
                        st.markdown(f"• {f}")
                    
                    if plan['name'].lower() == current_plan:
                        st.button("Current Plan", disabled=True, use_container_width=True, key=f"plan_{plan['name']}")
                    else:
                        if st.button("Upgrade", use_container_width=True, key=f"plan_{plan['name']}"):
                            st.info("Stripe checkout coming soon!")


# =============================================================================
# MAIN APP
# =============================================================================

def main():
    """Main application entry point."""
    
    # Initialize session (demo mode)
    init_session()
    apply_custom_css()
    
    # Render app directly - no auth for GTM demo
    render_sidebar()
    
    # Route to current module
    module = st.session_state.get("current_module", "dashboard")
    
    module_map = {
        "dashboard": render_dashboard,
        "revenue": render_revenue,
        "pipelines": render_pipelines,
        "screen": render_screen,
        "interview": render_interview,
        "clients": render_clients,
        "deals": render_deals,
        "calls": render_calls,
        "content": render_content,
        "outreach": render_outreach,
        "ai": render_ai,
        "market": render_market,
        "workflows": render_workflows,
        "settings": render_settings,
    }
    
    render_func = module_map.get(module, render_dashboard)
    render_func()


if __name__ == "__main__":
    main()
