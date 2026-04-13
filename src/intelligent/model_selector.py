import re
from typing import Dict, List, Optional
from src.config.settings import settings

class IntelligentModelSelector:
    def __init__(self):
        self.model_capabilities = {
            "mistral:latest": {
                "strengths": ["general", "reasoning", "conversation"],
                "description": "Balanced model for general tasks",
                "context_window": 8192,
                "speed": "fast"
            },
            "deepseek-r1:7b": {
                "strengths": ["math", "logic", "coding", "analysis"],
                "description": "Strong in mathematical and logical reasoning",
                "context_window": 4096,
                "speed": "medium"
            },
            "gemma3:latest": {
                "strengths": ["creative", "writing", "summarization"],
                "description": "Good for creative tasks and content generation",
                "context_window": 8192,
                "speed": "fast"
            },
            "llama3:latest": {
                "strengths": ["research", "detailed", "comprehensive"],
                "description": "Best for detailed explanations and research",
                "context_window": 8192,
                "speed": "medium"
            }
        }
        
        # Keywords and patterns for different task types
        self.task_patterns = {
            "math": [
                r'\bcalculate\b', r'\bcompute\b', r'\bsolve\b', r'\bequation\b',
                r'\bmath\b', r'\bpercentage\b', r'\bratio\b', r'\balgebra\b',
                r'\bgeometry\b', r'\bstatistics\b', r'\bprobability\b', r'\b%\b',
                r'\bpercent\b', r'\bof\b', r'\bwhat is\b', r'\bfind\b'
            ],
            "coding": [
                r'\bcode\b', r'\bprogram\b', r'\bpython\b', r'\bjavascript\b',
                r'\bfunction\b', r'\balgorithm\b', r'\bdebug\b', r'\bscript\b',
                r'\bhtml\b', r'\bcss\b', r'\bapi\b', r'\bdatabase\b'
            ],
            "creative": [
                r'\bwrite\b', r'\bstory\b', r'\bpoem\b', r'\bcreative\b',
                r'\bimagine\b', r'\bdesign\b', r'\brainstorm\b', r'\binvent\b'
            ],
            "research": [
                r'\bresearch\b', r'\banalyze\b', r'\binvestigate\b', r'\bstudy\b',
                r'\bexplain\b', r'\bdetailed\b', r'\bcomprehensive\b', r'\bthorough\b'
            ],
            "conversation": [
                r'\bhello\b', r'\bhi\b', r'\bhow are\b', r'\bweather\b',
                r'\bfeeling\b', r'\bopinion\b', r'\bthink\b', r'\bbelieve\b'
            ]
        }
    
    def analyze_question(self, question: str) -> Dict[str, float]:
        """Analyze the question and return task type scores"""
        question_lower = question.lower()
        scores = {}
        
        for task_type, patterns in self.task_patterns.items():
            score = 0
            for pattern in patterns:
                matches = len(re.findall(pattern, question_lower))
                score += matches
            scores[task_type] = score
        
        return scores
    
    def select_best_model(self, question: str) -> str:
        """Select the best model based on the question analysis"""
        scores = self.analyze_question(question)
        
        # Determine primary task type
        max_score = max(scores.values())
        if max_score == 0:
            # No specific task detected, use general model
            primary_task = "general"
        else:
            primary_task = max(scores, key=scores.get)
        
        # Select model based on task type
        if primary_task == "math" or primary_task == "coding":
            return "deepseek-r1:7b"
        elif primary_task == "creative":
            return "gemma3:latest"
        elif primary_task == "research":
            return "llama3:latest"
        else:
            # Default to mistral for general tasks and conversation
            return "mistral:latest"
    
    def get_model_reasoning(self, question: str, selected_model: str) -> str:
        """Get explanation for why a model was selected"""
        scores = self.analyze_question(question)
        primary_task = max(scores, key=scores.get) if max(scores.values()) > 0 else "general"
        
        model_info = self.model_capabilities[selected_model]
        
        reasoning = f"Selected {selected_model} because:\n"
        reasoning += f"- Task identified: {primary_task}\n"
        reasoning += f"- Model strengths: {', '.join(model_info['strengths'])}\n"
        reasoning += f"- Description: {model_info['description']}"
        
        return reasoning
    
    def get_available_models(self) -> List[str]:
        """Get list of available models"""
        return settings.AVAILABLE_MODELS
    
    def get_model_info(self, model_name: str) -> Optional[Dict]:
        """Get information about a specific model"""
        return self.model_capabilities.get(model_name)
