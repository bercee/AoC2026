class Range:  
  '''
  Represents a range, in the spirit of Guava's Range class.
  Endpoints can be absent, and (presently) all ranges are openClosed.
  There's little reason to use this class directly, as the range()
  builtin provides this behavior for integers.
  '''
  def __init__(self, start, end, increment=1):
    if start and end and end < start:
      raise ValueError(f"End date cannot be before start {start}, {end}")
    self.start = start
    self.end = end
    self.increment = increment

  def __repr__(self):
    return '[%s\u2025%s)' % (
      self.start or '-\u221E',
      self.end   or '+\u221E'
    )

  def __eq__(self, other):
    return self.start == other.start and self.end == other.end

  def __hash__(self):
    return 31*hash(self.start) + hash(self.end)

  # def __iter__(self):
  #   cur = self.start
  #   while cur < self.end:
  #     yield cur
  #     cur = cur + self.increment
  def __iter__(self):
    yield self.start
    yield self.end

  def __contains__(self, elem):
    ret = True
    if self.start:
      ret = ret and self.start <= elem
    if self.end:
      ret = ret and elem < self.end
    return ret

  def all_below(self, upper, incl = True):
    return self.end <= upper if incl else self.end < upper

  def all_above(self, lower, incl = True):
    return self.start >= lower if incl else self.start > lower

  def total(self) -> int:
    return self.end - self.start + 1