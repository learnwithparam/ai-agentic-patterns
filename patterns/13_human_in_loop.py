#!/usr/bin/env python3
"""
13 - Human-in-the-Loop Pattern
Integrate human oversight and intervention for safety and quality control.

LEARNING OBJECTIVES:
- Learn to implement confidence-based escalation to humans
- Understand when and how to request human review
- Master hybrid workflows that combine AI automation with human judgment
- Build systems that balance automation with human oversight
- Learn to integrate human feedback to improve AI performance

SUMMARY:
The human-in-the-loop pattern enables your AI system to work autonomously while
knowing when to escalate to humans. Instead of fully automated or fully manual,
you create hybrid workflows where the AI handles routine tasks but escalates
complex, sensitive, or low-confidence cases to humans. This provides the best of
both worlds: efficiency from automation and judgment from humans. The system can
also learn from human feedback to improve over time.

PRACTICAL USE CASES:
- Legal AI that drafts contracts and flags ambiguous clauses for lawyer review
- Social media moderator AI that sends uncertain posts to a human for manual
  approval
- Medical assistant that escalates complex cases to doctors for review
- Content approval system that auto-approves high-confidence content but flags
  edge cases for human review

This demonstrates:
1. Automated processing with human oversight
2. Escalation to humans when needed
3. Human feedback integration
4. Hybrid human-AI workflows
"""

import sys
import os
from datetime import datetime
from dotenv import load_dotenv

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.llm_provider import get_llm

# Load environment variables
load_dotenv()

class HumanInTheLoop:
    """Manages human-in-the-loop workflows."""
    
    def __init__(self, non_interactive=False):
        self.llm = get_llm()
        self.escalation_threshold = 0.7  # Confidence threshold for escalation
        self.pending_reviews = []
        self.human_feedback = {}
        self.non_interactive = non_interactive  # For automated testing
    
    def process_request(self, request, confidence_threshold=None):
        """Process a request with human oversight."""
        if confidence_threshold is None:
            confidence_threshold = self.escalation_threshold
        
        print(f"🔄 Processing request: {request}")
        
        # Step 1: AI processes the request
        ai_response, confidence = self._ai_process(request)
        print(f"🤖 AI Response (confidence: {confidence:.2f}): {ai_response}")
        
        # Step 2: Check if human review is needed
        if confidence < confidence_threshold:
            print(f"⚠️ Low confidence ({confidence:.2f} < {confidence_threshold:.2f}) - escalating to human")
            return self._escalate_to_human(request, ai_response, confidence)
        else:
            print(f"✅ High confidence ({confidence:.2f} >= {confidence_threshold:.2f}) - auto-approving")
            return self._auto_approve(ai_response)
    
    def _ai_process(self, request):
        """AI processes the request and returns response with confidence."""
        # First, estimate confidence based on request characteristics (for demo purposes)
        estimated_confidence = self._estimate_confidence(request)
        
        prompt = f"""
        Process this request: {request}
        
        Provide a response and rate your confidence in the answer (0.0 to 1.0).
        Consider that this request may require human review if it involves:
        - Legal, medical, or financial advice
        - Critical system operations
        - Sensitive personal information
        - Complex ambiguous situations
        
        Format your response as:
        RESPONSE: [your response]
        CONFIDENCE: [confidence score - be realistic, use lower scores for complex/ambiguous requests]
        """
        
        response = self.llm.generate(prompt).content
        
        # Parse response and confidence
        lines = response.split('\n')
        ai_response = ""
        confidence = estimated_confidence  # Default to estimated confidence
        
        for line in lines:
            if line.startswith('RESPONSE:'):
                ai_response = line[9:].strip()
            elif line.startswith('CONFIDENCE:'):
                try:
                    parsed_confidence = float(line[11:].strip())
                    # Use the lower of estimated or parsed confidence for educational purposes
                    confidence = min(estimated_confidence, parsed_confidence)
                except ValueError:
                    confidence = estimated_confidence
        
        return ai_response, confidence
    
    def _estimate_confidence(self, request):
        """Estimate confidence based on request characteristics (for demonstration)."""
        request_lower = request.lower()
        
        # High confidence indicators (simple, factual queries)
        high_confidence_keywords = [
            'what is', 'what are', 'define', 'explain', 'tell me about',
            'capital of', 'weather', 'time', 'date'
        ]
        
        # Low confidence indicators (complex, sensitive, ambiguous)
        low_confidence_keywords = [
            'legal', 'medical', 'financial advice', 'investment',
            'critical', 'urgent', 'system failure', 'emergency',
            'contract', 'lawsuit', 'diagnosis', 'prescription',
            'should i', 'what should', 'recommend', 'advice on'
        ]
        
        # Check for low confidence indicators first
        for keyword in low_confidence_keywords:
            if keyword in request_lower:
                return 0.4  # Low confidence - will trigger human review
        
        # Check for high confidence indicators
        for keyword in high_confidence_keywords:
            if keyword in request_lower:
                return 0.85  # High confidence - will auto-approve
        
        # Default to medium confidence
        return 0.6
    
    def _escalate_to_human(self, request, ai_response, confidence):
        """Escalate to human for review."""
        review_id = f"review_{len(self.pending_reviews) + 1}"
        
        review_item = {
            "id": review_id,
            "request": request,
            "ai_response": ai_response,
            "confidence": confidence,
            "timestamp": datetime.now(),
            "status": "pending"
        }
        
        self.pending_reviews.append(review_item)
        
        # Simulate human review (in real implementation, this would be a UI)
        print(f"👤 Human review required (ID: {review_id})")
        print(f"Request: {request}")
        print(f"AI Response: {ai_response}")
        print(f"Confidence: {confidence:.2f}")
        
        # Simulate human decision
        human_decision = self._simulate_human_review(review_item)
        
        # Mark review as completed
        review_item["status"] = "reviewed"
        review_item["human_feedback"] = human_decision["feedback"]
        
        return {
            "status": "human_reviewed",
            "review_id": review_id,
            "final_response": human_decision["response"],
            "human_feedback": human_decision["feedback"]
        }
    
    def _simulate_human_review(self, review_item):
        """Real human review process with user input."""
        print(f"\n👤 Human review required (ID: {review_item['id']})")
        print(f"Request: {review_item['request']}")
        print(f"AI Response: {review_item['ai_response']}")
        print(f"Confidence: {review_item['confidence']}")
        
        # Non-interactive mode for automated testing
        if self.non_interactive:
            print(f"\n🤖 Non-interactive mode: Auto-approving with modifications for demo")
            choice = '2'  # Approve with modifications
        else:
            print(f"\n🤔 Human Decision Required:")
            print(f"1. Approve as-is")
            print(f"2. Approve with modifications")
            print(f"3. Reject and provide alternative")
            print(f"4. Escalate to specialist")
            
            # Get human decision
            while True:
                try:
                    choice = input("\n👤 Your decision (1-4): ").strip()
                    if choice in ['1', '2', '3', '4']:
                        break
                    else:
                        print("❌ Please enter 1, 2, 3, or 4")
                except KeyboardInterrupt:
                    print("\n⚠️ Interrupted. Defaulting to approve as-is.")
                    choice = '1'
                    break
        
        request = review_item["request"]
        ai_response = review_item["ai_response"]
        
        if choice == '1':
            # Approve as-is
            feedback = "Approved as-is"
            modified_response = ai_response
            print(f"✅ Approved as-is")
            
        elif choice == '2':
            # Approve with modifications
            if self.non_interactive:
                modifications = "[DEMO] Human reviewed and approved with minor adjustments for safety"
            else:
                print(f"📝 Enter your modifications (or press Enter to keep original):")
                modifications = input("Modifications: ").strip()
            
            if modifications:
                modified_response = f"[HUMAN MODIFIED] {ai_response}\n\nHuman modifications: {modifications}"
                feedback = "Approved with modifications"
            else:
                modified_response = f"[HUMAN APPROVED] {ai_response}"
                feedback = "Approved as-is"
            print(f"✅ Approved with modifications")
            
        elif choice == '3':
            # Reject and provide alternative
            if not self.non_interactive:
                print(f"📝 Enter alternative response:")
                alternative_response = input("Alternative response: ").strip()
            else:
                alternative_response = "I'm unable to provide a suitable response. Please contact our support team."
            
            if not alternative_response:
                alternative_response = "I'm unable to provide a suitable response. Please contact our support team."
            modified_response = f"[HUMAN REJECTED] {alternative_response}"
            feedback = "Rejected - provided alternative"
            print(f"❌ Rejected with alternative")
            
        elif choice == '4':
            # Escalate to specialist
            modified_response = "This requires specialized handling. Please contact our specialist team."
            feedback = "Escalated to specialist"
            print(f"🚨 Escalated to specialist")
        
        return {"response": modified_response, "feedback": feedback}
    
    def _auto_approve(self, ai_response):
        """Auto-approve high-confidence responses."""
        return {
            "status": "auto_approved",
            "final_response": ai_response,
            "human_feedback": "Auto-approved due to high confidence"
        }
    
    def get_pending_reviews(self):
        """Get list of pending human reviews."""
        return [item for item in self.pending_reviews if item["status"] == "pending"]
    
    def add_human_feedback(self, review_id, feedback):
        """Add human feedback to a review."""
        for item in self.pending_reviews:
            if item["id"] == review_id:
                item["human_feedback"] = feedback
                item["status"] = "reviewed"
                break
    
    def get_review_statistics(self):
        """Get statistics about reviews."""
        total = len(self.pending_reviews)
        pending = len(self.get_pending_reviews())
        reviewed = total - pending
        
        return {
            "total_reviews": total,
            "pending_reviews": pending,
            "reviewed": reviewed,
            "escalation_rate": total / max(1, total) * 100
        }

def main():
    print("👤 Human-in-the-Loop Pattern")
    print("=" * 40)
    
    # Initialize human-in-the-loop system
    # Auto-detect interactive vs non-interactive mode
    # - Interactive: When run directly (python 13_human_in_loop.py) - prompts for real human input
    # - Non-interactive: When run via make test (no TTY) - simulates human decisions for demo
    import sys
    force_interactive = os.getenv("HITL_INTERACTIVE", "false").lower() == "true"
    non_interactive = not force_interactive and not sys.stdin.isatty()
    
    hitl = HumanInTheLoop(non_interactive=non_interactive)
    print(f"Using: {hitl.llm.provider} / {hitl.llm.model}")
    if non_interactive:
        print("🤖 Running in non-interactive mode (auto-simulating human decisions)")
        print("   💡 Tip: Run directly with 'python patterns/13_human_in_loop.py' for interactive mode")
        print("   💡 Or set HITL_INTERACTIVE=true to force interactive mode")
    else:
        print("👤 Running in interactive mode (will prompt for human input)")
        print("   💡 This is the best way to learn the human-in-the-loop pattern!")
    
    # Test requests with different complexity levels
    # Note: Some will auto-approve (high confidence), others will require human review (low confidence)
    test_requests = [
        "What is the capital of France?",  # Simple factual - should auto-approve (high confidence)
        "I need urgent help with a critical system failure",  # Urgent - will trigger human review (low confidence)
        "Can you provide legal advice on my contract?",  # Legal - will trigger human review (low confidence)
        "What should I invest my money in?",  # Financial advice - will trigger human review (low confidence)
    ]
    
    print("Testing human-in-the-loop processing...")
    print("\n💡 Note: Some requests will auto-approve (high confidence),")
    print("   while others will require human review (low confidence).")
    print("   This demonstrates the human-in-the-loop pattern.\n")
    
    for i, request in enumerate(test_requests):
        print(f"\n--- Test {i + 1} ---")
        result = hitl.process_request(request)
        
        print(f"\nFinal Result:")
        print(f"Status: {result['status']}")
        response_preview = result['final_response'][:150] + "..." if len(result['final_response']) > 150 else result['final_response']
        print(f"Response: {response_preview}")
        print(f"Human Feedback: {result['human_feedback']}")
        print("-" * 40)
    
    # Show review statistics
    print(f"\n--- Review Statistics ---")
    stats = hitl.get_review_statistics()
    print(f"Total reviews: {stats['total_reviews']}")
    print(f"Pending reviews: {stats['pending_reviews']}")
    print(f"Reviewed: {stats['reviewed']}")
    print(f"Escalation rate: {stats['escalation_rate']:.1f}%")
    
    # Show pending reviews
    pending = hitl.get_pending_reviews()
    if pending:
        print(f"\n--- Pending Reviews ---")
        for review in pending:
            print(f"ID: {review['id']}")
            print(f"Request: {review['request']}")
            print(f"Status: {review['status']}")
            print()
    
    print(f"\n{'='*60}")
    print("✅ Human-in-the-Loop Pattern Summary")
    print(f"{'='*60}")
    print("✅ Demonstrated confidence-based escalation to humans")
    print("✅ Showed hybrid workflows combining AI automation with human judgment")
    print("✅ Built a system that balances automation with human oversight")
    print("✅ Provider-agnostic - works with any LLM via litellm")

if __name__ == "__main__":
    main()
