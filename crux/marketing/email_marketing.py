"""
VibeStream - Email Marketing
This module handles email campaigns and drip sequences using SendGrid
"""

import os
import json
import logging
import time
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Union

from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail, Email, To, Content, TemplateId, Personalization

logger = logging.getLogger(__name__)

class EmailTemplate:
    """
    Email template model for drip campaigns
    """
    def __init__(
        self,
        template_id: str,
        subject: str,
        body_html: Optional[str] = None,
        body_text: Optional[str] = None,
        name: Optional[str] = None,
        description: Optional[str] = None
    ):
        self.template_id = template_id
        self.subject = subject
        self.body_html = body_html
        self.body_text = body_text
        self.name = name or f"Template {template_id}"
        self.description = description or ""
        
    def to_dict(self) -> Dict[str, Any]:
        """Convert template to dictionary"""
        return {
            "template_id": self.template_id,
            "subject": self.subject,
            "name": self.name,
            "description": self.description,
            "has_html": self.body_html is not None,
            "has_text": self.body_text is not None
        }

class DripStep:
    """
    Step in a drip campaign sequence
    """
    def __init__(
        self, 
        template: EmailTemplate,
        delay_days: int = 0,
        delay_hours: int = 0,
        name: Optional[str] = None,
        conditions: Optional[Dict[str, Any]] = None
    ):
        self.template = template
        self.delay_days = delay_days
        self.delay_hours = delay_hours
        self.name = name or f"Step - {template.name}"
        self.conditions = conditions or {}
        
    @property
    def delay_seconds(self) -> int:
        """Get total delay in seconds"""
        return (self.delay_days * 86400) + (self.delay_hours * 3600)
        
    def to_dict(self) -> Dict[str, Any]:
        """Convert step to dictionary"""
        return {
            "name": self.name,
            "template": self.template.to_dict(),
            "delay_days": self.delay_days,
            "delay_hours": self.delay_hours,
            "conditions": self.conditions
        }

class DripCampaign:
    """
    Email drip campaign sequence
    """
    def __init__(
        self,
        campaign_id: str,
        name: str,
        description: Optional[str] = None,
        steps: Optional[List[DripStep]] = None
    ):
        self.campaign_id = campaign_id
        self.name = name
        self.description = description or ""
        self.steps = steps or []
        
    def add_step(self, step: DripStep) -> None:
        """Add a step to the campaign"""
        self.steps.append(step)
        
    def to_dict(self) -> Dict[str, Any]:
        """Convert campaign to dictionary"""
        return {
            "campaign_id": self.campaign_id,
            "name": self.name,
            "description": self.description,
            "steps": [step.to_dict() for step in self.steps],
            "step_count": len(self.steps)
        }

class Subscriber:
    """
    Email subscriber model
    """
    def __init__(
        self,
        email: str,
        first_name: Optional[str] = None,
        last_name: Optional[str] = None,
        attributes: Optional[Dict[str, Any]] = None,
        subscribed_at: Optional[str] = None,
        subscription_source: Optional[str] = None
    ):
        self.email = email
        self.first_name = first_name or ""
        self.last_name = last_name or ""
        self.attributes = attributes or {}
        self.subscribed_at = subscribed_at or datetime.now().isoformat()
        self.subscription_source = subscription_source or "website"
        
    @property
    def full_name(self) -> str:
        """Get full name"""
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.first_name or self.last_name or ""
        
    def to_dict(self) -> Dict[str, Any]:
        """Convert subscriber to dictionary"""
        return {
            "email": self.email,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "full_name": self.full_name,
            "subscribed_at": self.subscribed_at,
            "subscription_source": self.subscription_source,
            "attributes": self.attributes
        }
        
    def get_personalization(self) -> Dict[str, Any]:
        """Get personalization data for email templates"""
        data = {
            "email": self.email,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "full_name": self.full_name
        }
        
        # Add custom attributes
        for key, value in self.attributes.items():
            if key not in data:  # Don't override standard fields
                data[key] = value
                
        return data

class EmailCampaignManager:
    """
    Manager for email marketing campaigns
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize email marketing manager
        
        Args:
            config (dict, optional): Configuration dictionary
        """
        self.config = config or {}
        
        # Get API key from config or environment
        self.api_key = self.config.get('SENDGRID_API_KEY', os.environ.get('SENDGRID_API_KEY', ''))
        self.from_email = self.config.get('EMAIL_FROM', os.environ.get('EMAIL_FROM', 'noreply@vibestream.io'))
        self.from_name = self.config.get('EMAIL_FROM_NAME', os.environ.get('EMAIL_FROM_NAME', 'VibeStream'))
        
        # Initialize SendGrid client
        self.client = None
        if self.api_key:
            try:
                self.client = SendGridAPIClient(self.api_key)
                logger.info("SendGrid client initialized")
            except Exception as e:
                logger.error(f"Error initializing SendGrid client: {e}")
        
        # Data directories
        self.data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
        self.templates_file = os.path.join(self.data_dir, "email_templates.json")
        self.campaigns_file = os.path.join(self.data_dir, "email_campaigns.json")
        self.subscribers_file = os.path.join(self.data_dir, "email_subscribers.json")
        self.campaign_history_file = os.path.join(self.data_dir, "email_campaign_history.json")
        
        # Create data directory if it doesn't exist
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)
            
        # Load existing data
        self.templates = self._load_templates()
        self.campaigns = self._load_campaigns()
        self.subscribers = self._load_subscribers()
        self.campaign_history = self._load_campaign_history()
    
    def is_configured(self) -> bool:
        """
        Check if email marketing is properly configured
        
        Returns:
            bool: True if configured, False otherwise
        """
        return self.client is not None and bool(self.api_key)
    
    def send_single_email(
        self,
        to_email: str,
        subject: str,
        html_content: Optional[str] = None,
        text_content: Optional[str] = None,
        from_email: Optional[str] = None,
        from_name: Optional[str] = None,
        template_id: Optional[str] = None,
        personalization: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Send a single email
        
        Args:
            to_email (str): Recipient email address
            subject (str): Email subject
            html_content (str, optional): HTML email content
            text_content (str, optional): Plain text email content
            from_email (str, optional): Sender email address
            from_name (str, optional): Sender name
            template_id (str, optional): SendGrid template ID
            personalization (dict, optional): Template personalization data
            
        Returns:
            dict: Response with status information
        """
        if not self.is_configured():
            return {"success": False, "error": "SendGrid API not configured"}
            
        # Set default sender
        from_email = from_email or self.from_email
        from_name = from_name or self.from_name
        
        try:
            # Create message
            message = Mail(
                from_email=Email(from_email, from_name),
                to_emails=To(to_email),
                subject=subject
            )
            
            # Set content if not using template
            if not template_id:
                if html_content:
                    message.content = Content("text/html", html_content)
                elif text_content:
                    message.content = Content("text/plain", text_content)
                else:
                    return {"success": False, "error": "Either content or template_id is required"}
            else:
                # Use template
                message.template_id = TemplateId(template_id)
                
                # Add personalization
                if personalization:
                    personalization_data = Personalization()
                    personalization_data.add_to(To(to_email))
                    
                    for key, value in personalization.items():
                        personalization_data.dynamic_template_data = {
                            key: value for key, value in personalization.items()
                        }
                    
                    message.add_personalization(personalization_data)
            
            # Send email
            response = self.client.send(message)
            
            return {
                "success": True,
                "message": "Email sent successfully",
                "status_code": response.status_code
            }
            
        except Exception as e:
            logger.error(f"Error sending email: {e}")
            return {"success": False, "error": str(e)}
    
    def create_template(
        self,
        subject: str,
        body_html: Optional[str] = None,
        body_text: Optional[str] = None,
        name: Optional[str] = None,
        description: Optional[str] = None
    ) -> Optional[EmailTemplate]:
        """
        Create a new email template
        
        Args:
            subject (str): Email subject
            body_html (str, optional): HTML content
            body_text (str, optional): Plain text content
            name (str, optional): Template name
            description (str, optional): Template description
            
        Returns:
            EmailTemplate: Created template or None if error
        """
        if not body_html and not body_text:
            logger.error("Template must have either HTML or text content")
            return None
            
        # Generate a simple template ID for local storage
        template_id = f"template_{int(time.time())}_{len(self.templates) + 1}"
        
        # Create template
        template = EmailTemplate(
            template_id=template_id,
            subject=subject,
            body_html=body_html,
            body_text=body_text,
            name=name or f"Template {len(self.templates) + 1}",
            description=description
        )
        
        # Store template
        self.templates[template_id] = template
        self._save_templates()
        
        return template
        
    def get_template(self, template_id: str) -> Optional[EmailTemplate]:
        """
        Get a template by ID
        
        Args:
            template_id (str): Template ID
            
        Returns:
            EmailTemplate: Template object or None if not found
        """
        return self.templates.get(template_id)
        
    def create_campaign(
        self,
        name: str,
        description: Optional[str] = None
    ) -> DripCampaign:
        """
        Create a new drip campaign
        
        Args:
            name (str): Campaign name
            description (str, optional): Campaign description
            
        Returns:
            DripCampaign: Created campaign
        """
        # Generate campaign ID
        campaign_id = f"campaign_{int(time.time())}_{len(self.campaigns) + 1}"
        
        # Create campaign
        campaign = DripCampaign(
            campaign_id=campaign_id,
            name=name,
            description=description
        )
        
        # Store campaign
        self.campaigns[campaign_id] = campaign
        self._save_campaigns()
        
        return campaign
        
    def add_campaign_step(
        self,
        campaign_id: str,
        template_id: str,
        delay_days: int = 0,
        delay_hours: int = 0,
        name: Optional[str] = None,
        conditions: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Add a step to a drip campaign
        
        Args:
            campaign_id (str): Campaign ID
            template_id (str): Template ID
            delay_days (int): Days to wait before sending
            delay_hours (int): Hours to wait before sending
            name (str, optional): Step name
            conditions (dict, optional): Conditions for sending
            
        Returns:
            dict: Status information
        """
        # Get campaign and template
        campaign = self.campaigns.get(campaign_id)
        template = self.templates.get(template_id)
        
        if not campaign:
            return {"success": False, "error": f"Campaign not found: {campaign_id}"}
            
        if not template:
            return {"success": False, "error": f"Template not found: {template_id}"}
            
        # Create step
        step = DripStep(
            template=template,
            delay_days=delay_days,
            delay_hours=delay_hours,
            name=name,
            conditions=conditions
        )
        
        # Add step to campaign
        campaign.add_step(step)
        self._save_campaigns()
        
        return {
            "success": True,
            "message": "Campaign step added",
            "step": step.to_dict()
        }
        
    def get_campaign(self, campaign_id: str) -> Optional[DripCampaign]:
        """
        Get a campaign by ID
        
        Args:
            campaign_id (str): Campaign ID
            
        Returns:
            DripCampaign: Campaign object or None if not found
        """
        return self.campaigns.get(campaign_id)
        
    def list_campaigns(self) -> List[Dict[str, Any]]:
        """
        Get list of all campaigns
        
        Returns:
            list: List of campaign dictionaries
        """
        return [campaign.to_dict() for campaign in self.campaigns.values()]
        
    def add_subscriber(
        self,
        email: str,
        first_name: Optional[str] = None,
        last_name: Optional[str] = None,
        attributes: Optional[Dict[str, Any]] = None,
        subscription_source: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Add a new subscriber
        
        Args:
            email (str): Subscriber email
            first_name (str, optional): Subscriber first name
            last_name (str, optional): Subscriber last name
            attributes (dict, optional): Additional attributes
            subscription_source (str, optional): Source of subscription
            
        Returns:
            dict: Status information
        """
        # Check if subscriber already exists
        if email in self.subscribers:
            return {
                "success": False,
                "error": f"Subscriber already exists: {email}",
                "subscriber": self.subscribers[email].to_dict()
            }
            
        # Create subscriber
        subscriber = Subscriber(
            email=email,
            first_name=first_name,
            last_name=last_name,
            attributes=attributes,
            subscription_source=subscription_source
        )
        
        # Store subscriber
        self.subscribers[email] = subscriber
        self._save_subscribers()
        
        return {
            "success": True,
            "message": "Subscriber added successfully",
            "subscriber": subscriber.to_dict()
        }
        
    def get_subscriber(self, email: str) -> Optional[Subscriber]:
        """
        Get a subscriber by email
        
        Args:
            email (str): Subscriber email
            
        Returns:
            Subscriber: Subscriber object or None if not found
        """
        return self.subscribers.get(email)
        
    def list_subscribers(self) -> List[Dict[str, Any]]:
        """
        Get list of all subscribers
        
        Returns:
            list: List of subscriber dictionaries
        """
        return [subscriber.to_dict() for subscriber in self.subscribers.values()]
        
    def enroll_in_campaign(
        self,
        email: str,
        campaign_id: str,
        start_time: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Enroll a subscriber in a drip campaign
        
        Args:
            email (str): Subscriber email
            campaign_id (str): Campaign ID
            start_time (str, optional): ISO format start time. If None, use current time.
            
        Returns:
            dict: Status information
        """
        # Get subscriber and campaign
        subscriber = self.subscribers.get(email)
        campaign = self.campaigns.get(campaign_id)
        
        if not subscriber:
            return {"success": False, "error": f"Subscriber not found: {email}"}
            
        if not campaign:
            return {"success": False, "error": f"Campaign not found: {campaign_id}"}
            
        # Set start time
        start_time = start_time or datetime.now().isoformat()
        
        # Create enrollment record
        enrollment = {
            "subscriber_email": email,
            "campaign_id": campaign_id,
            "start_time": start_time,
            "current_step": 0,
            "status": "active",
            "next_send_time": start_time,  # Will be updated after processing first step
            "completed": False
        }
        
        # Add to history
        if "enrollments" not in self.campaign_history:
            self.campaign_history["enrollments"] = []
            
        self.campaign_history["enrollments"].append(enrollment)
        self._save_campaign_history()
        
        return {
            "success": True,
            "message": f"Subscriber enrolled in campaign: {campaign.name}",
            "enrollment": enrollment
        }
        
    def send_test_email(
        self,
        to_email: str,
        template_id: str,
        personalization: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Send a test email using a template
        
        Args:
            to_email (str): Recipient email
            template_id (str): Template ID
            personalization (dict, optional): Personalization data
            
        Returns:
            dict: Status information
        """
        # Get template
        template = self.templates.get(template_id)
        
        if not template:
            return {"success": False, "error": f"Template not found: {template_id}"}
            
        # Send email
        return self.send_single_email(
            to_email=to_email,
            subject=template.subject,
            html_content=template.body_html,
            text_content=template.body_text,
            personalization=personalization
        )
        
    def process_drip_campaigns(self) -> Dict[str, Any]:
        """
        Process pending drip campaign emails
        
        Note: In a production environment, this would be run by a scheduled task
        
        Returns:
            dict: Status information with counts
        """
        if not self.is_configured():
            return {"success": False, "error": "SendGrid API not configured"}
            
        if "enrollments" not in self.campaign_history:
            return {"success": True, "message": "No enrollments to process", "sent": 0}
            
        now = datetime.now().isoformat()
        sent_count = 0
        error_count = 0
        
        for i, enrollment in enumerate(self.campaign_history["enrollments"]):
            if enrollment["status"] != "active" or enrollment["completed"]:
                continue
                
            # Check if it's time to send next email
            if enrollment["next_send_time"] <= now:
                # Get campaign and subscriber
                campaign_id = enrollment["campaign_id"]
                email = enrollment["subscriber_email"]
                
                campaign = self.campaigns.get(campaign_id)
                subscriber = self.subscribers.get(email)
                
                if not campaign or not subscriber:
                    # Skip if campaign or subscriber no longer exists
                    continue
                    
                # Get current step
                step_index = enrollment["current_step"]
                if step_index >= len(campaign.steps):
                    # Campaign completed
                    enrollment["completed"] = True
                    enrollment["status"] = "completed"
                    continue
                    
                step = campaign.steps[step_index]
                
                # Send email
                result = self.send_single_email(
                    to_email=email,
                    subject=step.template.subject,
                    html_content=step.template.body_html,
                    text_content=step.template.body_text,
                    personalization=subscriber.get_personalization()
                )
                
                if result["success"]:
                    sent_count += 1
                    
                    # Update enrollment
                    enrollment["current_step"] += 1
                    
                    # Calculate next send time if there are more steps
                    if enrollment["current_step"] < len(campaign.steps):
                        next_step = campaign.steps[enrollment["current_step"]]
                        next_time = datetime.fromisoformat(now) + timedelta(seconds=next_step.delay_seconds)
                        enrollment["next_send_time"] = next_time.isoformat()
                    else:
                        enrollment["completed"] = True
                        enrollment["status"] = "completed"
                        
                    # Record send
                    if "sends" not in self.campaign_history:
                        self.campaign_history["sends"] = []
                        
                    self.campaign_history["sends"].append({
                        "subscriber_email": email,
                        "campaign_id": campaign_id,
                        "step_index": step_index,
                        "template_id": step.template.template_id,
                        "sent_time": now,
                        "success": True
                    })
                else:
                    error_count += 1
                    
                    # Record error
                    if "errors" not in self.campaign_history:
                        self.campaign_history["errors"] = []
                        
                    self.campaign_history["errors"].append({
                        "subscriber_email": email,
                        "campaign_id": campaign_id,
                        "step_index": step_index,
                        "template_id": step.template.template_id,
                        "error_time": now,
                        "error": result.get("error", "Unknown error")
                    })
        
        # Save updates
        self._save_campaign_history()
        
        return {
            "success": True,
            "message": "Drip campaigns processed",
            "sent": sent_count,
            "errors": error_count
        }
        
    def get_campaign_stats(self, campaign_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Get stats for drip campaigns
        
        Args:
            campaign_id (str, optional): Campaign ID to filter by
            
        Returns:
            dict: Stats information
        """
        stats = {
            "total_subscribers": len(self.subscribers),
            "total_campaigns": len(self.campaigns),
            "active_enrollments": 0,
            "completed_enrollments": 0,
            "total_sends": 0,
            "total_errors": 0,
            "campaigns": {}
        }
        
        # Process enrollments
        if "enrollments" in self.campaign_history:
            for enrollment in self.campaign_history["enrollments"]:
                c_id = enrollment["campaign_id"]
                
                if campaign_id and c_id != campaign_id:
                    continue
                    
                if c_id not in stats["campaigns"]:
                    campaign = self.campaigns.get(c_id)
                    stats["campaigns"][c_id] = {
                        "name": campaign.name if campaign else "Unknown",
                        "active_enrollments": 0,
                        "completed_enrollments": 0,
                        "sends": 0,
                        "errors": 0
                    }
                    
                if enrollment["status"] == "active" and not enrollment["completed"]:
                    stats["active_enrollments"] += 1
                    stats["campaigns"][c_id]["active_enrollments"] += 1
                elif enrollment["completed"]:
                    stats["completed_enrollments"] += 1
                    stats["campaigns"][c_id]["completed_enrollments"] += 1
        
        # Process sends
        if "sends" in self.campaign_history:
            stats["total_sends"] = len(self.campaign_history["sends"])
            
            for send in self.campaign_history["sends"]:
                c_id = send["campaign_id"]
                
                if campaign_id and c_id != campaign_id:
                    continue
                    
                if c_id in stats["campaigns"]:
                    stats["campaigns"][c_id]["sends"] += 1
        
        # Process errors
        if "errors" in self.campaign_history:
            stats["total_errors"] = len(self.campaign_history["errors"])
            
            for error in self.campaign_history["errors"]:
                c_id = error["campaign_id"]
                
                if campaign_id and c_id != campaign_id:
                    continue
                    
                if c_id in stats["campaigns"]:
                    stats["campaigns"][c_id]["errors"] += 1
        
        return stats
    
    def _load_templates(self) -> Dict[str, EmailTemplate]:
        """Load email templates from file"""
        templates = {}
        
        if os.path.exists(self.templates_file):
            try:
                with open(self.templates_file, 'r') as f:
                    data = json.load(f)
                    
                for template_id, template_data in data.items():
                    templates[template_id] = EmailTemplate(
                        template_id=template_id,
                        subject=template_data.get("subject", ""),
                        body_html=template_data.get("body_html"),
                        body_text=template_data.get("body_text"),
                        name=template_data.get("name"),
                        description=template_data.get("description")
                    )
            except Exception as e:
                logger.error(f"Error loading templates: {e}")
                
        return templates
        
    def _save_templates(self) -> None:
        """Save email templates to file"""
        try:
            data = {}
            for template_id, template in self.templates.items():
                data[template_id] = {
                    "subject": template.subject,
                    "body_html": template.body_html,
                    "body_text": template.body_text,
                    "name": template.name,
                    "description": template.description
                }
                
            with open(self.templates_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving templates: {e}")
            
    def _load_campaigns(self) -> Dict[str, DripCampaign]:
        """Load drip campaigns from file"""
        campaigns = {}
        
        if os.path.exists(self.campaigns_file):
            try:
                with open(self.campaigns_file, 'r') as f:
                    data = json.load(f)
                    
                for campaign_id, campaign_data in data.items():
                    campaign = DripCampaign(
                        campaign_id=campaign_id,
                        name=campaign_data.get("name", ""),
                        description=campaign_data.get("description")
                    )
                    
                    # Load steps
                    for step_data in campaign_data.get("steps", []):
                        template_id = step_data.get("template_id")
                        template = self.templates.get(template_id)
                        
                        if template:
                            step = DripStep(
                                template=template,
                                delay_days=step_data.get("delay_days", 0),
                                delay_hours=step_data.get("delay_hours", 0),
                                name=step_data.get("name"),
                                conditions=step_data.get("conditions")
                            )
                            campaign.add_step(step)
                            
                    campaigns[campaign_id] = campaign
            except Exception as e:
                logger.error(f"Error loading campaigns: {e}")
                
        return campaigns
        
    def _save_campaigns(self) -> None:
        """Save drip campaigns to file"""
        try:
            data = {}
            for campaign_id, campaign in self.campaigns.items():
                steps_data = []
                for step in campaign.steps:
                    step_data = {
                        "template_id": step.template.template_id,
                        "delay_days": step.delay_days,
                        "delay_hours": step.delay_hours,
                        "name": step.name,
                        "conditions": step.conditions
                    }
                    steps_data.append(step_data)
                    
                data[campaign_id] = {
                    "name": campaign.name,
                    "description": campaign.description,
                    "steps": steps_data
                }
                
            with open(self.campaigns_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving campaigns: {e}")
            
    def _load_subscribers(self) -> Dict[str, Subscriber]:
        """Load subscribers from file"""
        subscribers = {}
        
        if os.path.exists(self.subscribers_file):
            try:
                with open(self.subscribers_file, 'r') as f:
                    data = json.load(f)
                    
                for email, subscriber_data in data.items():
                    subscribers[email] = Subscriber(
                        email=email,
                        first_name=subscriber_data.get("first_name"),
                        last_name=subscriber_data.get("last_name"),
                        attributes=subscriber_data.get("attributes", {}),
                        subscribed_at=subscriber_data.get("subscribed_at"),
                        subscription_source=subscriber_data.get("subscription_source")
                    )
            except Exception as e:
                logger.error(f"Error loading subscribers: {e}")
                
        return subscribers
        
    def _save_subscribers(self) -> None:
        """Save subscribers to file"""
        try:
            data = {}
            for email, subscriber in self.subscribers.items():
                data[email] = {
                    "first_name": subscriber.first_name,
                    "last_name": subscriber.last_name,
                    "attributes": subscriber.attributes,
                    "subscribed_at": subscriber.subscribed_at,
                    "subscription_source": subscriber.subscription_source
                }
                
            with open(self.subscribers_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving subscribers: {e}")
            
    def _load_campaign_history(self) -> Dict[str, Any]:
        """Load campaign history from file"""
        history = {}
        
        if os.path.exists(self.campaign_history_file):
            try:
                with open(self.campaign_history_file, 'r') as f:
                    history = json.load(f)
            except Exception as e:
                logger.error(f"Error loading campaign history: {e}")
                
        return history
        
    def _save_campaign_history(self) -> None:
        """Save campaign history to file"""
        try:
            with open(self.campaign_history_file, 'w') as f:
                json.dump(self.campaign_history, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving campaign history: {e}")