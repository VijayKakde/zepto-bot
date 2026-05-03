
import json
import re

import re

def parse_items(user_message: str) -> list:
    raw_items = re.split(r'[,\n]+', user_message)
    
    items = []
    for raw in raw_items:
        raw = raw.strip()
        if not raw:
            continue
        
        # Match quantity at START like "3 maggi" or "2kg onions"
        match = re.match(
            r'^(\d+\.?\d*)\s*(kg|g|l|ml|pcs|packets?|pc|x)?\s+(.+)$',
            raw, re.IGNORECASE
        )
        
        if match:
            quantity = match.group(1).strip()
            name = match.group(3).strip()
        else:
            # Match quantity at END like "maggi 3"
            match2 = re.match(
                r'^(.+?)\s+(\d+\.?\d*)\s*(kg|g|l|ml|pcs|packets?|pc|x)?$',
                raw, re.IGNORECASE
            )
            if match2:
                name = match2.group(1).strip()
                quantity = match2.group(2).strip()
            else:
                name = raw
                quantity = "1"
        
        if name:
            items.append({"name": name, "quantity": quantity})
    
    return items