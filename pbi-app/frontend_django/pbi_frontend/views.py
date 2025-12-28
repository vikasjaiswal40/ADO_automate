"""
PBI Frontend Views - Enterprise Grade Work Item Management
Consolidated version with integrated backend services (no HTTP calls)
"""
import json
import logging
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.urls import reverse_lazy

# Import local services (consolidated from backend)
from .services.config import config
from .services.ado_service import AzureDevOpsService, PBIModel
from .services.azure_ai_service import AzureAIFoundryService
from .services.work_item_transformer_service import (
    WorkItemTransformerService,
    WorkItemTransformRequest
)

logger = logging.getLogger(__name__)

# Initialize services globally (lazily initialized on first use)
_ado_service = None
_ai_service = None
_transformer_service = None


def get_ado_service():
    """Get or create Azure DevOps service instance"""
    global _ado_service
    if _ado_service is None:
        try:
            _ado_service = AzureDevOpsService(
                organization_url=config.ado.ado_organization_url,
                project=config.ado.ado_project,
                pat_token=config.ado.ado_pat_token.get_secret_value()
            )
        except Exception as e:
            logger.error(f"Failed to initialize ADO service: {e}")
            _ado_service = None
    return _ado_service


def get_ai_service():
    """Get or create Azure AI service instance"""
    global _ai_service
    if _ai_service is None:
        try:
            _ai_service = AzureAIFoundryService()
        except Exception as e:
            logger.error(f"Failed to initialize AI service: {e}")
            _ai_service = None
    return _ai_service


def get_transformer_service():
    """Get or create Work Item Transformer service instance"""
    global _transformer_service
    if _transformer_service is None:
        ai_service = get_ai_service()
        _transformer_service = WorkItemTransformerService(ai_service=ai_service)
    return _transformer_service


def check_backend_status():
    """Check if the backend services are available (now integrated)"""
    return True  # Always available since services are integrated


def get_ado_status():
    """Get Azure DevOps connection status"""
    try:
        ado_service = get_ado_service()
        if ado_service:
            connected = ado_service.test_connection()
            return {
                "connected": connected,
                "organization": config.ado.ado_organization_url,
                "project": config.ado.ado_project
            }
        return {"connected": False, "error": "ADO service not initialized"}
    except Exception as e:
        return {"connected": False, "error": str(e)}


def get_ai_status():
    """Get Azure AI service status"""
    try:
        ai_service = get_ai_service()
        if ai_service:
            available = ai_service.is_available()
            return {
                "available": available,
                "agent_name": ai_service.agent_name if available else None
            }
        return {"available": False, "error": "AI service not initialized"}
    except Exception as e:
        return {"available": False, "error": str(e)}


class CustomLoginView(LoginView):
    """Standalone Premium Login Page"""
    template_name = 'pbi_frontend/login.html'
    redirect_authenticated_user = True
    
    def get_success_url(self):
        return reverse_lazy('pbi_frontend:dashboard')


@login_required
def dashboard(request):
    """Main Command Center Dashboard"""
    backend_status = check_backend_status()
    ado_status = get_ado_status()
    ai_status = get_ai_status()
    
    context = {
        "page_title": "Command Center",
        "backend_connected": backend_status,
        "ado_status": ado_status,
        "ai_status": ai_status,
    }
    return render(request, "pbi_frontend/dashboard.html", context)


@login_required
def transform(request):
    """PBIS Creation Tool"""
    context = {
        "page_title": "AI PBI Creator",
        "work_item_types": [
            {"value": "Epic", "label": "Epic", "description": "Large body of work spanning multiple sprints"},
            {"value": "Feature", "label": "Feature", "description": "Deliverable functionality under an Epic"},
            {"value": "PBI", "label": "Product Backlog Item", "description": "User Story sized for a single sprint"},
            {"value": "Task", "label": "Task", "description": "Technical implementation work"},
            {"value": "Bug", "label": "Bug", "description": "Defect or issue with existing functionality"},
        ],
        "transformed_item": None,
        "error": None,
        "ai_prompt": None,
        "ai_response": None,
    }
    
    if request.method == "POST":
        work_item_type = request.POST.get("work_item_type", "PBI")
        description = request.POST.get("description", "")
        additional_context = request.POST.get("context", "")
        
        if description:
            try:
                # Use the local transformer service directly
                transformer = get_transformer_service()
                # Transform item
                request_model = WorkItemTransformRequest(
                    work_item_type=work_item_type,
                    description=description,
                    context=additional_context if additional_context else None,
                    persona=request.POST.get('persona', 'Business Owner')
                )
                
                result = transformer.transform_work_item(request_model)
                
                # Convert to dict for template
                result_dict = {
                    "refinedPromptSentToAI": result.refinedPromptSentToAI,
                    "aiResponse": {
                        "workItemType": result.aiResponse.workItemType,
                        "title": result.aiResponse.title,
                        "description": result.aiResponse.description,
                        "acceptanceCriteria": result.aiResponse.acceptanceCriteria,
                        # New hierarchy fields
                        "child_features": [
                            {
                                "title": feature.title,
                                "description": feature.description,
                                "acceptanceCriteria": feature.acceptanceCriteria,
                                "child_pbis": [
                                    {
                                        "title": pbi.title,
                                        "description": pbi.description,
                                        "acceptanceCriteria": pbi.acceptanceCriteria
                                    } for pbi in feature.child_pbis
                                ]
                            } for feature in result.aiResponse.child_features
                        ],
                        "child_pbis": [
                            {
                                "title": pbi.title,
                                "description": pbi.description,
                                "acceptanceCriteria": pbi.acceptanceCriteria
                            } for pbi in result.aiResponse.child_pbis
                        ],
                        # Legacy fields (for backward compatibility)
                        "dependencies": [
                            {"title": dep.title, "description": dep.description}
                            for dep in result.aiResponse.dependencies
                        ],
                        "child_items": [
                            {
                                "title": item.title,
                                "description": item.description,
                                "workItemType": item.workItemType,
                                "acceptanceCriteria": item.acceptanceCriteria
                            } for item in result.aiResponse.child_items
                        ]
                    }
                }
                
                context["transformed_item"] = result_dict
                context["ai_prompt"] = result_dict.get("refinedPromptSentToAI", "")
                context["ai_response"] = json.dumps(result_dict.get("aiResponse", {}), indent=2)
                context["success"] = True
                
            except Exception as e:
                logger.error(f"Transform error: {e}")
                context["error"] = f"Error: {str(e)}"
    
    return render(request, "pbi_frontend/transform.html", context)


def pbi_list(request):
    """View existing PBIs"""
    context = {
        "page_title": "Work Items",
        "work_items": [],
        "error": None,
    }
    
    try:
        ado_service = get_ado_service()
        if ado_service:
            # Get work items from ADO service directly
            work_items = ado_service.get_work_items(work_item_type="Issue", top=20)
            context["work_items"] = work_items
        else:
            context["error"] = "Azure DevOps service not available"
    except Exception as e:
        context["error"] = f"Error loading work items: {str(e)}"
    
    return render(request, "pbi_frontend/pbi_list.html", context)


@login_required
@require_http_methods(["POST"])
def create_work_item(request):
    """API endpoint to create work item in Azure DevOps.
    
    This endpoint is protected by:
    - login_required: User must be authenticated
    - CSRF: Request must include valid CSRF token
    """
    try:
        data = json.loads(request.body)
        
        # Validate required fields
        if not data.get("title"):
            return JsonResponse({"success": False, "error": "Title is required"}, status=400)
        
        ado_service = get_ado_service()
        if not ado_service:
            logger.error("ADO service unavailable for work item creation")
            return JsonResponse({
                "success": False, 
                "error": "Azure DevOps service not available. Please check configuration."
            }, status=503)
        
        # Create PBI model from request data
        pbi = PBIModel(
            title=data.get("title", ""),
            description=data.get("description", ""),
            work_item_type=data.get("work_item_type", "Issue"),
            acceptance_criteria=data.get("acceptance_criteria"),
            priority=data.get("priority", 2),
            effort=data.get("effort"),
            assigned_to=data.get("assigned_to"),
            tags=data.get("tags", []),
            parent_id=data.get("parent_id")
        )
        
        logger.info(f"Creating work item: {pbi.title} (type: {pbi.work_item_type})")
        
        # Create work item using ADO service
        result = ado_service.create_pbi(pbi)
        
        if result.success:
            logger.info(f"Work item created successfully: ID={result.work_item_id}")
        else:
            logger.warning(f"Work item creation failed: {result.message}")
        
        return JsonResponse({
            "success": result.success,
            "message": result.message,
            "work_item_id": result.work_item_id,
            "work_item_url": result.work_item_url
        })
        
    except json.JSONDecodeError as e:
        logger.error(f"Invalid JSON in request body: {e}")
        return JsonResponse({"success": False, "error": "Invalid JSON in request body"}, status=400)
    except Exception as e:
        logger.exception(f"Create work item error: {e}")
        return JsonResponse({"success": False, "error": "An unexpected error occurred"}, status=500)


def health(request):
    """Health check endpoint for Azure App Service and monitoring.

    Returns detailed status of all service dependencies.
    """
    import time
    start_time = time.time()

    ado_status = get_ado_status()
    ai_status = get_ai_status()

    # Test AI direct connection if requested
    ai_direct_test = None
    if request.GET.get('test_ai') == 'true':
        ai_service = get_ai_service()
        if ai_service:
            ai_direct_test = ai_service.test_direct_connection()

    # Determine overall health
    is_healthy = ado_status.get("connected", False) or ai_status.get("available", False)
    status = "healthy" if is_healthy else "degraded"

    response_time = round((time.time() - start_time) * 1000, 2)  # ms

    response_data = {
        "status": status,
        "version": config.app.app_version,
        "app_name": config.app.app_name,
        "response_time_ms": response_time,
        "services": {
            "azure_devops": {
                "status": "connected" if ado_status.get("connected") else "disconnected",
                "organization": ado_status.get("organization", ""),
                "project": ado_status.get("project", ""),
            },
            "azure_ai": {
                "status": "available" if ai_status.get("available") else "unavailable",
                "agent": ai_status.get("agent_name", ""),
            }
        },
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    }

    # Add direct test results if requested
    if ai_direct_test:
        response_data["ai_direct_test"] = ai_direct_test

    return JsonResponse(response_data)

