# Floating point: points of the Mandelbrot set on a 1200 by 1200 grid.
module Floats
  def self.run : Int32
    size = 1200
    inside = 0
    size.times do |row|
      size.times do |column|
        a = column * 3.0 / size - 2.0
        b = row * 3.0 / size - 1.5
        x = 0.0
        y = 0.0
        turn = 0
        while turn < 200 && x * x + y * y < 4.0
          x, y = x * x - y * y + a, 2.0 * x * y + b
          turn += 1
        end
        inside += 1 if turn == 200
      end
    end
    inside
  end
end

puts Floats.run
