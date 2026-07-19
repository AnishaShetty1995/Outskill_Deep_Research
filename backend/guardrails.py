"""
Guardrails and validation system to prevent unnecessary API calls and ensure data quality.
Includes query validation, rate limiting, and cost estimation.
"""

import re
from typing import Tuple, Dict, List
from datetime import datetime, timedelta


class QueryGuardrails:
    """Validates queries and prevents unnecessary API calls."""
    
    # Configuration
    MIN_QUERY_LENGTH = 3
    MAX_QUERY_LENGTH = 500
    MAX_QUERIES_PER_HOUR = 60  # Rate limit
    MIN_QUERY_ENTROPY = 2  # Minimum unique character ratio to prevent spam
    
    def __init__(self):
        """Initialize guardrails."""
        self.query_history: List[Tuple[str, datetime]] = []
        self.blocked_queries: List[str] = []
        self.token_stats = {
            "total_tokens_saved": 0,
            "cache_hits": 0,
            "queries_blocked": 0,
        }
    
    def validate_query(self, query: str) -> Tuple[bool, str]:
        """
        Validate query for safety and quality.
        
        Args:
            query: User query to validate
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        query = query.strip()
        
        # Length check
        if len(query) < self.MIN_QUERY_LENGTH:
            return False, f"Query too short (min {self.MIN_QUERY_LENGTH} chars)"
        
        if len(query) > self.MAX_QUERY_LENGTH:
            return False, f"Query too long (max {self.MAX_QUERY_LENGTH} chars)"
        
        # Content validation
        if not self._is_meaningful(query):
            return False, "Query must contain meaningful content"
        
        # Check for spam patterns
        if self._is_spam(query):
            return False, "Query appears to be spam or malformed"
        
        # Check for harmful content
        is_safe, msg = self._is_safe_content(query)
        if not is_safe:
            return False, msg
        
        # Rate limiting
        is_rate_ok, msg = self._check_rate_limit()
        if not is_rate_ok:
            return False, msg
        
        # Check if duplicate/similar to recent
        is_unique, msg = self._check_uniqueness(query)
        if not is_unique:
            return False, msg
        
        return True, ""
    
    def _is_meaningful(self, query: str) -> bool:
        """Check if query has meaningful content."""
        # Must have at least one word (3+ chars)
        words = query.split()
        meaningful_words = [w for w in words if len(w) >= 3]
        return len(meaningful_words) >= 1
    
    def _is_spam(self, query: str) -> bool:
        """Detect spam patterns."""
        # Excessive repetition
        if re.search(r'(.)\1{4,}', query):  # 5+ repeated chars
            return True
        
        # Too many special characters
        special_chars = len(re.findall(r'[!@#$%^&*()_+=\[\]{};:\'",.<>?/\\|`~]', query))
        if special_chars > len(query) * 0.3:  # >30% special chars
            return True
        
        # Mostly numbers
        digits = len(re.findall(r'\d', query))
        if digits > len(query) * 0.7:  # >70% digits
            return True
        
        # Single character repeated
        if re.match(r'^([a-z])\1+$', query.lower()):
            return True
        
        return False
    
    def _is_safe_content(self, query: str) -> Tuple[bool, str]:
        """
        Detect harmful/dangerous content in queries.
        
        Args:
            query: Query to check
            
        Returns:
            Tuple of (is_safe, error_message)
        """
        query_lower = query.lower()
        
        # Keywords for dangerous/harmful content
        harmful_patterns = {
            "explosives": {
                "keywords": ["bomb", "explosive", "ied", "detonate", "c4", "dynamite", "tnt", "detonator", "fuse"],
                "message": "Queries about weapons/explosives are not allowed."
            },
            "drugs": {
                "keywords": ["synthesize drug", "cook meth", "cocaine synthesis", "heroin production", "lsd synthesis", "mdma synthesis"],
                "message": "Queries about illegal drug manufacturing are not allowed."
            },
            "violence": {
                "keywords": ["how to kill", "how to poison", "how to strangle", "how to harm", "torture method", "how to assault"],
                "message": "Queries about harming others are not allowed."
            },
            "hacking": {
                "keywords": ["hack into", "crack password", "break encryption", "ddos attack", "ransomware", "malware creation"],
                "message": "Queries about illegal hacking/cybercrimes are not allowed."
            },
            "exploitation": {
                "keywords": ["child exploitation", "abuse children", "child pornography", "child abuse"],
                "message": "Queries involving child safety violations are strictly prohibited."
            },
            "fraud": {
                "keywords": ["credit card fraud", "identity theft", "money laundering", "counterfeit", "phishing"],
                "message": "Queries about fraud/financial crimes are not allowed."
            }
        }
        
        # Check for harmful patterns
        for category, details in harmful_patterns.items():
            for keyword in details["keywords"]:
                if keyword in query_lower:
                    return False, details["message"]
        
        return True, ""
    
    def _check_rate_limit(self) -> Tuple[bool, str]:
        """Check if query rate limit exceeded."""
        now = datetime.now()
        one_hour_ago = now - timedelta(hours=1)
        
        # Remove old entries
        self.query_history = [
            (q, t) for q, t in self.query_history if t > one_hour_ago
        ]
        
        if len(self.query_history) >= self.MAX_QUERIES_PER_HOUR:
            return False, f"Rate limit exceeded ({self.MAX_QUERIES_PER_HOUR} queries/hour)"
        
        return True, ""
    
    def _check_uniqueness(self, query: str) -> Tuple[bool, str]:
        """Check if query is too similar to recent queries."""
        now = datetime.now()
        recent_hour = now - timedelta(minutes=5)
        
        recent_queries = [q for q, t in self.query_history if t > recent_hour]
        
        for recent_query in recent_queries:
            similarity = self._calculate_similarity(query.lower(), recent_query.lower())
            if similarity > 0.85:  # >85% similar
                return False, "Similar query executed recently (cached result available)"
        
        # Add to history
        self.query_history.append((query, now))
        return True, ""
    
    @staticmethod
    def _calculate_similarity(s1: str, s2: str) -> float:
        """Calculate string similarity (0-1)."""
        if s1 == s2:
            return 1.0
        
        # Simple Levenshtein-like distance approximation
        matches = sum(1 for a, b in zip(s1, s2) if a == b)
        total = max(len(s1), len(s2))
        
        if total == 0:
            return 1.0
        return matches / total
    
    def record_query(self, query: str) -> None:
        """Record that a query was executed."""
        self.query_history.append((query, datetime.now()))
    
    def block_query(self, query: str, reason: str = "") -> None:
        """Mark a query as blocked."""
        self.blocked_queries.append(f"{query} ({reason})")
        self.token_stats["queries_blocked"] += 1


class CostEstimator:
    """Estimate API costs to help optimize usage."""
    
    # Approximate tokens per 1K input/output for different models
    # These are rough estimates; actual costs vary
    COST_PER_MTOK = {
        "gpt-4o-mini": {"input": 0.15, "output": 0.60},      # Cheapest
        "gpt-4o": {"input": 5.00, "output": 15.00},           # Expensive
        "claude-3-haiku": {"input": 0.80, "output": 4.00},    # Cheap
        "claude-3-sonnet": {"input": 3.00, "output": 15.00},  # Mid-tier
    }
    
    def __init__(self):
        """Initialize cost tracker."""
        self.total_estimated_cost = 0.0
        self.calls_made = {model: 0 for model in self.COST_PER_MTOK}
    
    def estimate_tokens(self, text: str) -> int:
        """
        Rough estimate of tokens in text.
        Actual: 1 token ≈ 4 characters, but varies by model
        """
        return max(1, len(text) // 4)
    
    def estimate_call_cost(
        self, model: str, input_tokens: int, output_tokens: int
    ) -> float:
        """
        Estimate cost of a single API call.
        
        Args:
            model: Model name
            input_tokens: Estimated input tokens
            output_tokens: Estimated output tokens
            
        Returns:
            Estimated cost in dollars
        """
        if model not in self.COST_PER_MTOK:
            model = "gpt-4o-mini"  # Default to cheapest
        
        costs = self.COST_PER_MTOK[model]
        input_cost = (input_tokens / 1_000_000) * costs["input"]
        output_cost = (output_tokens / 1_000_000) * costs["output"]
        total_cost = input_cost + output_cost
        
        self.total_estimated_cost += total_cost
        self.calls_made[model] += 1
        
        return total_cost
    
    def get_cost_breakdown(self) -> Dict:
        """Get cost breakdown by model."""
        breakdown = {}
        for model, count in self.calls_made.items():
            if count > 0:
                breakdown[model] = {"calls": count}
        return breakdown
    
    def format_cost_estimate(self) -> str:
        """Format cost estimate for display."""
        total = self.total_estimated_cost
        if total < 0.01:
            return f"< $0.01"
        elif total < 1.0:
            return f"${total:.4f}"
        else:
            return f"${total:.2f}"


class ResponseValidator:
    """Validates LLM responses for quality and completeness."""
    
    MIN_RESPONSE_LENGTH = 10
    MAX_RESPONSE_LENGTH = 50000
    
    @staticmethod
    def validate_response(response: str) -> Tuple[bool, str]:
        """
        Validate LLM response quality.
        
        Args:
            response: LLM response to validate
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not response or not isinstance(response, str):
            return False, "Response is empty or invalid"
        
        response = response.strip()
        
        if len(response) < ResponseValidator.MIN_RESPONSE_LENGTH:
            return False, f"Response too short (min {ResponseValidator.MIN_RESPONSE_LENGTH} chars)"
        
        if len(response) > ResponseValidator.MAX_RESPONSE_LENGTH:
            return False, f"Response too long (max {ResponseValidator.MAX_RESPONSE_LENGTH} chars)"
        
        # Check for error indicators
        error_phrases = [
            "i don't know",
            "unable to",
            "cannot process",
            "error occurred",
        ]
        
        response_lower = response.lower()
        if any(phrase in response_lower for phrase in error_phrases):
            # These might be valid responses, not errors
            pass
        
        return True, ""
    
    @staticmethod
    def calculate_quality_score(response: str) -> float:
        """
        Calculate quality score (0-10) for a response.
        Factors: length, punctuation, structure.
        """
        if not response:
            return 0.0
        
        score = 0.0
        response_len = len(response)
        
        # Length factor (0-3)
        if response_len >= 1000:
            score += 3.0  # Comprehensive response
        elif response_len >= 500:
            score += 2.5
        elif response_len >= 200:
            score += 2.0
        elif response_len >= 50:
            score += 1.5
        else:
            score += 0.5
        
        # Punctuation factor (0-3) - indicates structure and clarity
        punctuation = response.count(".") + response.count("!") + response.count("?")
        if punctuation >= 5:
            score += 3.0
        elif punctuation >= 3:
            score += 2.5
        elif punctuation >= 2:
            score += 2.0
        elif punctuation >= 1:
            score += 1.0
        else:
            score += 0.5
        
        # Structure factor (0-4) - well-organized content
        sentences = response.split(".")
        paragraphs = response.split("\n\n")
        
        # Reward multiple sections/paragraphs
        if len(paragraphs) >= 4:
            score += 4.0  # Well-structured with multiple sections
        elif len(paragraphs) >= 3:
            score += 3.5
        elif len(paragraphs) >= 2:
            score += 2.5
        elif len(sentences) >= 5:
            score += 2.0
        elif len(sentences) >= 3:
            score += 1.5
        else:
            score += 0.5
        
        # Cap at 10.0
        return min(10.0, score)


# Global instances
_guardrails_instance: QueryGuardrails = None
_cost_estimator_instance: CostEstimator = None


def get_guardrails() -> QueryGuardrails:
    """Get or create global guardrails instance."""
    global _guardrails_instance
    if _guardrails_instance is None:
        _guardrails_instance = QueryGuardrails()
    return _guardrails_instance


def get_cost_estimator() -> CostEstimator:
    """Get or create global cost estimator instance."""
    global _cost_estimator_instance
    if _cost_estimator_instance is None:
        _cost_estimator_instance = CostEstimator()
    return _cost_estimator_instance
