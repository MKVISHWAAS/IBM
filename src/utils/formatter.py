"""Output formatting utilities."""

from typing import List, Dict, Any


class Formatter:
    """Formats output for display."""
    
    @staticmethod
    def format_duration(minutes: float) -> str:
        """
        Format duration in a human-readable way.
        
        Args:
            minutes: Duration in minutes
            
        Returns:
            Formatted duration string
        """
        if minutes < 1:
            seconds = int(minutes * 60)
            return f"{seconds}s"
        elif minutes < 60:
            return f"{minutes:.1f}min"
        else:
            hours = int(minutes // 60)
            mins = int(minutes % 60)
            return f"{hours}h {mins}min"
    
    @staticmethod
    def format_percentage(value: float) -> str:
        """
        Format percentage value.
        
        Args:
            value: Percentage value
            
        Returns:
            Formatted percentage string
        """
        return f"{value:.1f}%"
    
    @staticmethod
    def format_table(headers: List[str], rows: List[List[str]]) -> str:
        """
        Format data as a markdown table.
        
        Args:
            headers: Table headers
            rows: Table rows
            
        Returns:
            Formatted markdown table
        """
        # Calculate column widths
        col_widths = [len(h) for h in headers]
        for row in rows:
            for i, cell in enumerate(row):
                col_widths[i] = max(col_widths[i], len(str(cell)))
        
        # Build table
        lines = []
        
        # Header
        header_line = "| " + " | ".join(
            h.ljust(col_widths[i]) for i, h in enumerate(headers)
        ) + " |"
        lines.append(header_line)
        
        # Separator
        separator = "|" + "|".join("-" * (w + 2) for w in col_widths) + "|"
        lines.append(separator)
        
        # Rows
        for row in rows:
            row_line = "| " + " | ".join(
                str(cell).ljust(col_widths[i]) for i, cell in enumerate(row)
            ) + " |"
            lines.append(row_line)
        
        return "\n".join(lines)
    
    @staticmethod
    def format_list(items: List[str], bullet: str = "-") -> str:
        """
        Format items as a bulleted list.
        
        Args:
            items: List items
            bullet: Bullet character
            
        Returns:
            Formatted list
        """
        return "\n".join(f"{bullet} {item}" for item in items)
    
    @staticmethod
    def format_priority_stars(priority: int) -> str:
        """
        Format priority as stars.
        
        Args:
            priority: Priority level (1-5)
            
        Returns:
            Star string
        """
        return "⭐" * min(max(priority, 1), 5)
    
    @staticmethod
    def truncate_text(text: str, max_length: int = 50) -> str:
        """
        Truncate text to maximum length.
        
        Args:
            text: Text to truncate
            max_length: Maximum length
            
        Returns:
            Truncated text
        """
        if len(text) <= max_length:
            return text
        return text[:max_length - 3] + "..."

# Made with Bob
