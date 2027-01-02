require "spec"
require "../src/greeter"

describe Greeter do
  it "sorts the names" do
    Greeter.greet(["b", "a"]).should eq("Hello, a and b")
  end

  it "raises without names" do
    expect_raises(Greeter::NoName, "nobody") { Greeter.greet([] of String) }
    Greeter.polite([] of String).should eq("Hello, stranger")
  end

  it "keeps close! apart from close" do
    door = Greeter::Door.new
    door.close!
    door.steps.should eq(["lock", "close"])
  end
end
