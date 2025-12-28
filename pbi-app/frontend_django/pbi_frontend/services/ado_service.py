"""Azure DevOps service for PBI management"""

import base64
import json
import logging
from typing import Dict, List, Optional
from urllib.parse import urljoin

import requests
from pydantic import BaseModel

logger = logging.getLogger(__name__)


class PBIModel(BaseModel):
    """Model for Product Backlog Item"""
    title: str
    description: str
    work_item_type: str = "Issue"
    acceptance_criteria: Optional[str] = None
    priority: Optional[int] = 2
    effort: Optional[float] = None
    assigned_to: Optional[str] = None
    tags: Optional[List[str]] = []
    parent_id: Optional[int] = None


class ADOResponse(BaseModel):
    """Response model for ADO operations"""
    success: bool
    message: str
    work_item_id: Optional[int] = None
    work_item_url: Optional[str] = None


class AzureDevOpsService:
    """Service class for interacting with Azure DevOps"""

    def __init__(self, organization_url: str, project: str, pat_token: str):
        self.organization_url = organization_url.rstrip('/')
        self.project = project
        self.pat_token = pat_token
        self.api_version = "7.1"

        # Create authorization header
        auth_string = f":{pat_token}"
        encoded_auth = base64.b64encode(auth_string.encode()).decode()
        self.headers = {
            "Authorization": f"Basic {encoded_auth}",
            "Content-Type": "application/json-patch+json",
        }

    def _get_api_url(self, endpoint: str) -> str:
        """Construct API URL for given endpoint"""
        base_url = f"{self.organization_url}/{self.project}/_apis/"
        return urljoin(base_url, endpoint)

    def test_connection(self) -> bool:
        """Test connection to Azure DevOps"""
        try:
            # Use the project API endpoint directly
            url = f"{self.organization_url}/_apis/projects/{self.project}?api-version={self.api_version}"
            response = requests.get(url, headers=self.headers, timeout=10)
            return response.status_code == 200
        except Exception as e:
            logger.error(f"Connection test failed: {e}")
            return False

    def get_work_item_types(self) -> List[str]:
        """Get available work item types"""
        try:
            url = self._get_api_url(f"wit/workitemtypes?api-version={self.api_version}")
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()

            work_item_types = response.json().get("value", [])
            return [wit["name"] for wit in work_item_types]
        except Exception as e:
            logger.error(f"Failed to get work item types: {e}")
            return []

    def create_pbi(self, pbi: PBIModel) -> ADOResponse:
        """Create a Product Backlog Item in Azure DevOps"""
        try:
            # Combine description and acceptance criteria for Basic process template
            full_description = pbi.description.replace('\n', '<br>')
            if pbi.acceptance_criteria:
                formatted_criteria = pbi.acceptance_criteria.replace('\n', '<br>')
                full_description += f"<br><br><strong>Acceptance Criteria:</strong><br>{formatted_criteria}"

            # Construct the work item data
            fields = [
                {
                    "op": "add",
                    "path": "/fields/System.Title",
                    "value": pbi.title
                },
                {
                    "op": "add",
                    "path": "/fields/System.Description",
                    "value": full_description
                },
                {
                    "op": "add",
                    "path": "/fields/System.WorkItemType",
                    "value": pbi.work_item_type
                }
            ]

            # Try to add acceptance criteria to dedicated field if it exists
            if pbi.acceptance_criteria:
                try:
                    fields_url = f"{self.organization_url}/{self.project}/_apis/wit/workitemtypes/{pbi.work_item_type}/fields?api-version={self.api_version}"
                    fields_response = requests.get(fields_url, headers=self.headers)

                    if fields_response.status_code == 200:
                        available_fields = fields_response.json().get("value", [])
                        acceptance_field_exists = any(
                            field.get("referenceName") == "Microsoft.VSTS.Common.AcceptanceCriteria"
                            for field in available_fields
                        )

                        if acceptance_field_exists:
                            fields.append({
                                "op": "add",
                                "path": "/fields/Microsoft.VSTS.Common.AcceptanceCriteria",
                                "value": pbi.acceptance_criteria
                            })
                            logger.info("Added acceptance criteria to dedicated field")
                        else:
                            logger.info("No dedicated acceptance criteria field available - included in description")
                except Exception as e:
                    logger.warning(f"Could not check for acceptance criteria field: {e}")

            if pbi.priority:
                fields.append({
                    "op": "add",
                    "path": "/fields/Microsoft.VSTS.Common.Priority",
                    "value": pbi.priority
                })

            if pbi.effort:
                fields.append({
                    "op": "add",
                    "path": "/fields/Microsoft.VSTS.Scheduling.Effort",
                    "value": pbi.effort
                })

            if pbi.assigned_to:
                fields.append({
                    "op": "add",
                    "path": "/fields/System.AssignedTo",
                    "value": pbi.assigned_to
                })

            if pbi.tags:
                fields.append({
                    "op": "add",
                    "path": "/fields/System.Tags",
                    "value": "; ".join(pbi.tags)
                })
            
            # Add Parent Link if specified
            if pbi.parent_id:
                fields.append({
                    "op": "add",
                    "path": "/relations/-",
                    "value": {
                        "rel": "System.LinkTypes.Hierarchy-Reverse",
                        "url": f"{self.organization_url}/{self.project}/_apis/wit/workItems/{pbi.parent_id}",
                        "attributes": {
                            "comment": "Parent link created by DevOpsAI Genius"
                        }
                    }
                })

            # Make the API call
            url = self._get_api_url(f"wit/workitems/${pbi.work_item_type}?api-version={self.api_version}")
            response = requests.post(url, headers=self.headers, json=fields)
            response.raise_for_status()

            # Parse response
            work_item = response.json()
            work_item_id = work_item.get("id")
            work_item_url = work_item.get("_links", {}).get("html", {}).get("href")

            return ADOResponse(
                success=True,
                message=f"PBI created successfully with ID: {work_item_id}",
                work_item_id=work_item_id,
                work_item_url=work_item_url
            )

        except requests.exceptions.RequestException as e:
            error_msg = f"Failed to create PBI: {e}"
            if hasattr(e, 'response') and e.response is not None:
                try:
                    error_detail = e.response.json()
                    error_msg = f"Failed to create PBI: {error_detail.get('message', str(e))}"
                except:
                    pass
            logger.error(error_msg)
            return ADOResponse(success=False, message=error_msg)

        except Exception as e:
            error_msg = f"Unexpected error creating PBI: {e}"
            logger.error(error_msg)
            return ADOResponse(success=False, message=error_msg)

    def create_epic_with_hierarchy(self, epic_data: Dict) -> Dict:
        """
        Create Epic with full hierarchy: Epic → Features → PBIs.
        All items are linked using parent-child relationships.

        Args:
            epic_data: Dictionary containing Epic data with child_features

        Returns:
            Dictionary with all created work item IDs
        """
        created_items = {
            'epic': None,
            'features': [],
            'pbis': []
        }

        try:
            # Step 1: Create the Epic
            epic_pbi = PBIModel(
                title=epic_data.get('title', ''),
                description=epic_data.get('description', ''),
                work_item_type='Epic',
                acceptance_criteria='\n'.join(epic_data.get('acceptanceCriteria', [])),
                priority=2,
                tags=['Epic', 'AI-Generated', 'DevOpsAI-Genius']
            )
            epic_result = self.create_pbi(epic_pbi)

            if not epic_result.success:
                logger.error(f"Failed to create Epic: {epic_result.message}")
                return created_items

            epic_id = epic_result.work_item_id
            created_items['epic'] = epic_id
            logger.info(f"Created Epic #{epic_id}: {epic_data.get('title')}")

            # Step 2: Create Features linked to Epic
            for feature_data in epic_data.get('child_features', []):
                feature_pbi = PBIModel(
                    title=feature_data.get('title', ''),
                    description=feature_data.get('description', ''),
                    work_item_type='Feature',
                    acceptance_criteria='\n'.join(feature_data.get('acceptanceCriteria', [])),
                    priority=2,
                    tags=['Feature', 'AI-Generated'],
                    parent_id=epic_id
                )
                feature_result = self.create_pbi(feature_pbi)

                if not feature_result.success:
                    logger.error(f"Failed to create Feature: {feature_result.message}")
                    continue

                feature_id = feature_result.work_item_id
                created_items['features'].append(feature_id)
                logger.info(f"Created Feature #{feature_id}: {feature_data.get('title')}")

                # Step 3: Create PBIs linked to this Feature
                for pbi_data in feature_data.get('child_pbis', []):
                    pbi = PBIModel(
                        title=pbi_data.get('title', ''),
                        description=pbi_data.get('description', ''),
                        work_item_type='Product Backlog Item',
                        acceptance_criteria='\n'.join(pbi_data.get('acceptanceCriteria', [])),
                        priority=2,
                        tags=['PBI', 'AI-Generated'],
                        parent_id=feature_id
                    )
                    pbi_result = self.create_pbi(pbi)

                    if pbi_result.success:
                        created_items['pbis'].append(pbi_result.work_item_id)
                        logger.info(f"Created PBI #{pbi_result.work_item_id}: {pbi_data.get('title')}")

            return created_items

        except Exception as e:
            logger.error(f"Error creating Epic hierarchy: {e}")
            return created_items

    def create_feature_with_pbis(self, feature_data: Dict) -> Dict:
        """
        Create Feature with PBIs: Feature → PBIs.
        All items are linked using parent-child relationships.

        Args:
            feature_data: Dictionary containing Feature data with child_pbis

        Returns:
            Dictionary with all created work item IDs
        """
        created_items = {
            'feature': None,
            'pbis': []
        }

        try:
            # Step 1: Create the Feature
            feature_pbi = PBIModel(
                title=feature_data.get('title', ''),
                description=feature_data.get('description', ''),
                work_item_type='Feature',
                acceptance_criteria='\n'.join(feature_data.get('acceptanceCriteria', [])),
                priority=2,
                tags=['Feature', 'AI-Generated', 'DevOpsAI-Genius']
            )
            feature_result = self.create_pbi(feature_pbi)

            if not feature_result.success:
                logger.error(f"Failed to create Feature: {feature_result.message}")
                return created_items

            feature_id = feature_result.work_item_id
            created_items['feature'] = feature_id
            logger.info(f"Created Feature #{feature_id}: {feature_data.get('title')}")

            # Step 2: Create PBIs linked to Feature
            for pbi_data in feature_data.get('child_pbis', []):
                pbi = PBIModel(
                    title=pbi_data.get('title', ''),
                    description=pbi_data.get('description', ''),
                    work_item_type='Product Backlog Item',
                    acceptance_criteria='\n'.join(pbi_data.get('acceptanceCriteria', [])),
                    priority=2,
                    tags=['PBI', 'AI-Generated'],
                    parent_id=feature_id
                )
                pbi_result = self.create_pbi(pbi)

                if pbi_result.success:
                    created_items['pbis'].append(pbi_result.work_item_id)
                    logger.info(f"Created PBI #{pbi_result.work_item_id}: {pbi_data.get('title')}")

            return created_items

        except Exception as e:
            logger.error(f"Error creating Feature hierarchy: {e}")
            return created_items

    def create_hierarchy(self, hierarchy_data: Dict) -> Dict:
        """
        Create work item hierarchy based on work item type.

        Args:
            hierarchy_data: Dictionary containing work item data with hierarchy

        Returns:
            Dictionary with all created work item IDs
        """
        work_item_type = hierarchy_data.get('workItemType', 'PBI')

        if work_item_type == 'Epic':
            return self.create_epic_with_hierarchy(hierarchy_data)
        elif work_item_type == 'Feature':
            return self.create_feature_with_pbis(hierarchy_data)
        else:
            # Single work item (PBI, Task, Bug)
            pbi = PBIModel(
                title=hierarchy_data.get('title', ''),
                description=hierarchy_data.get('description', ''),
                work_item_type=hierarchy_data.get('workItemType', 'Product Backlog Item'),
                acceptance_criteria='\n'.join(hierarchy_data.get('acceptanceCriteria', [])),
                priority=2,
                tags=[work_item_type, 'AI-Generated', 'DevOpsAI-Genius']
            )
            result = self.create_pbi(pbi)
            return {'work_item_id': result.work_item_id if result.success else None}

    def get_work_items(self, work_item_type: str = "Issue", top: int = 50) -> List[Dict]:
        """Get work items from the project"""
        try:
            wiql_query = {
                "query": f"""
                    SELECT [System.Id], [System.Title], [System.State], [System.AssignedTo]
                    FROM WorkItems
                    WHERE [System.TeamProject] = '{self.project}'
                    AND [System.WorkItemType] = '{work_item_type}'
                    ORDER BY [System.CreatedDate] DESC
                """
            }

            url = self._get_api_url(f"wit/wiql?api-version={self.api_version}")
            response = requests.post(url, headers=self.headers, json=wiql_query)
            response.raise_for_status()

            query_result = response.json()
            work_items = query_result.get("workItems", [])

            if not work_items:
                return []

            work_item_ids = [str(wi["id"]) for wi in work_items[:top]]
            ids_param = ",".join(work_item_ids)

            url = self._get_api_url(f"wit/workitems?ids={ids_param}&api-version={self.api_version}")
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()

            result = response.json()
            return result.get("value", [])

        except Exception as e:
            logger.error(f"Failed to get work items: {e}")
            return []
