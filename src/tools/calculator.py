import logging

logger = logging.getLogger(__name__)

class CalculatorTool:
    def calculate(self, expression):
        try:
            expression = expression.replace(' ', '')
            # Safe evaluation - only for basic math
            allowed_chars = set('0123456789+-*/().')
            if all(c in allowed_chars for c in expression):
                result = eval(expression)
                logger.info(f"Calculated: {expression} = {result}")
                return result
            return None
        except Exception as e:
            logger.error(f"Error: {e}")
            return None