from fintech_lab.money import to_minor


def solve(data):
    version = data['version']
    if type(version) is not int:
        return 'invalid'
    if version == 1 and type(data['amount']) is int:
        return data['amount']
    if version == 2:
        try:
            return to_minor(data['amount'], 'USD')
        except (ValueError, TypeError):
            return 'invalid'
    return 'invalid'
