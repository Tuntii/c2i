# Memory: builds and walks binary trees of depth 20, eight times.
module Objects
  class Node
    getter left : Node?
    getter right : Node?

    def initialize(@left : Node?, @right : Node?)
    end

    def count : Int32
      total = 1
      if one = @left
        total += one.count
      end
      if one = @right
        total += one.count
      end
      total
    end
  end

  def self.grow(depth : Int32) : Node
    return Node.new(nil, nil) if depth == 0
    Node.new(grow(depth - 1), grow(depth - 1))
  end

  def self.run : Int32
    total = 0
    8.times { total += grow(20).count }
    total
  end
end

puts Objects.run
