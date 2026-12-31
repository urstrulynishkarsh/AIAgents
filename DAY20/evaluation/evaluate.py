def check_tool(result,expectd_tool):
    for message in result['messages']:
        tool_cools=getattr(message,"tool_calls",[])
        for call in tool_cools:
            if call['name']==expectd_tool:
                return True

    return False