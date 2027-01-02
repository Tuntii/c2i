# Kemal'in yüzeyini geniş kullanan uygulama: asıl Kemal'le derlenir. Eşi `app.iyi` elle yazıldı;
# araç ikisine de dokunmaz, yoksa çeviri hatası karşılaştırmanın iki yanında birden gizlenirdi.
require "kemal"

class Teapot < Exception
end

class Gate < Kemal::Handler
  def call(env)
    env.response.headers["X-Gate"] = env.request.path
    return env.response.print("gate closed") if env.params.query["closed"]?
    call_next env
  end
end

class OnlyAdmin < Kemal::Handler
  only ["/admin", "/admin/:id"]
  exclude ["/open"], "POST"

  def call(env)
    return call_next(env) unless only_match?(env)
    env.response.headers["X-Admin"] = "1"
    call_next env
  end
end

def dump(params) : String
  String.build { |io| params.each { |k, v| io << k << "=" << v << ";" } }
end

logging false
public_folder ENV["PUBLIC"]
serve_static({"gzip" => true, "dir_listing" => ENV["MODE"]? != "custom", "dir_index" => ENV["MODE"]? != "custom"})
static_headers { |env, path, info| env.response.headers.add("X-Size", info.size.to_s) }

before_all { |env| env.response.headers["X-Before"] = "all"; env.set "who", "all" }
before_get("/f/*") { |env| env.set "who", "#{env.get("who")}+get" }
before_post("/f/one") { |env| halt env, 403, "no posts" }
after_all("/f/*") { |env| env.response.headers["X-After"] = env.get("who").to_s }
use Gate.new
use OnlyAdmin.new
use "/api", OnlyAdmin.new

get("/") { "root" }
get("/nil") { nil }
get("/number") { 42 }
get("/users/:id") { |env| "user #{env.params.url["id"]}" }
get("/users/:id/posts/:post") { |env| dump(env.params.url) }
get("/files/*path") { |env| "files #{env.params.url["path"]}" }
get("/q") { |env| dump(env.params.query) }
get("/all") { |env| env.params.query.fetch_all("a").join(",") }
get("/admin") { "admin" }
get("/admin/:id") { |env| "admin #{env.params.url["id"]}" }
get("/f/:name") { |env| "f #{env.params.url["name"]} #{env.get("who")}" }
post("/f/one") { "never" }
post("/form") { |env| dump(env.params.body) }
put("/form") { |env| "put #{dump(env.params.body)}" }
patch("/form") { |env| "patch #{dump(env.params.body)}" }
delete("/form") { |env| "delete #{dump(env.params.query)}" }
options("/form") { |env| env.response.headers["Allow"] = "GET"; "" }
post("/json") { |env| env.params.json.to_json }
post("/raw") { |env| "#{env.request.body.try(&.gets_to_end).inspect}" }
post("/upload") do |env|
  files = env.params.files.map { |name, file| "#{name}:#{file.filename}:#{file.size}:#{file.headers["Content-Type"]?}:#{file.tempfile.gets_to_end}" }
  "#{files.join("|")} #{dump(env.params.body)}"
end
post("/uploads") { |env| env.params.all_files.map { |name, files| "#{name}=#{files.map(&.filename).join(",")}" }.join(";") }
get("/headers") { |env| "#{env.request.headers["X-One"]?.inspect} #{env.request.headers["X-Two"]?.inspect}" }
get("/cookies") do |env|
  env.response.cookies << HTTP::Cookie.new("seen", "a-b", path: "/", http_only: true, max_age: 60.seconds)
  env.request.cookies.map { |c| "#{c.name}=#{c.value}" }.join("|")
end
get("/redirect") { |env| env.redirect "/users/1?a=b c" }
get("/redirect/body") { |env| env.redirect "/", 301, body: "moved" }
get("/halt") { |env| halt env, 401, "halted" }
get("/status/:code") { |env| env.response.status_code = env.params.url["code"].to_i; "code" }
get("/empty/:code") { |env| env.response.status_code = env.params.url["code"].to_i; nil }
get("/as/json") { |env| env.json({a: 1, b: [1.5, nil, "ç\n"], c: {d: true}}) }
get("/as/html") { |env| env.html "<b>ç</b>" }
get("/as/text") { |env| env.status(202).text "düz" }
get("/as/xml") { |env| env.xml "<a/>" }
get("/boom") { raise "boom" }
get("/teapot") { raise Teapot.new("short and stout") }
get("/late") { |env| env.response.print "written"; env.response.flush; raise "after" }
get("/send") { |env| send_file env, File.join(ENV["PUBLIC"], "hello.txt") }
get("/send/name") { |env| send_file env, File.join(ENV["PUBLIC"], "hello.txt"), "text/x-own", filename: "é \"q\".txt" }
get("/send/bytes") { |env| send_file env, "bytes".to_slice, filename: "b.bin", disposition: "inline" }
get("/send/none") { |env| send_file env, "/no/such/file" }
get("/big") { "0123456789" * 20_000 }
get("/stream") { |env| 3.times { |i| env.response.print "part#{i}"; env.response.flush } }
get("/length") { |env| env.response.content_length = 3; "abc" }
get("/path") { |env| "#{env.request.path} #{env.request.resource} #{env.request.query.inspect} #{env.request.method}" }
get("/ünlü/:ad") { |env| "ünlü #{env.params.url["ad"]}" }
sse("/events") { |stream, _| 2.times { |i| stream.send("a\nb#{i}", event: "tick", id: i.to_s) }; stream.comment "end" }
ws("/chat/:room") do |socket, env|
  room = env.ws_route_lookup.params["room"]
  socket.on_message { |text| text == "bye" ? socket.close(:normal_closure, "bye") : socket.send("#{room}: #{text}") }
  socket.on_binary { |bytes| socket.send(bytes) }
end

api = Kemal::Router.new
api.before { |env| env.response.headers["X-Api"] = "v1" }
api.get("/things/:id") { |env| "thing #{env.params.url["id"]}" }
api.post("/things") { |env| env.status(201); "made #{dump(env.params.body)}" }
api.namespace("/deep") { get("/er") { "deeper" } }
mount "/api", api

error(Teapot) { |env, ex| env.response.status_code = 418; "teapot #{ex.message}" }
error(403) { |_, _| "custom 403" }
if ENV["MODE"]? == "custom"
  error(404) { |env, _| "custom 404 #{env.request.path}" }
  error(500) { |_, ex| "custom 500 #{ex.message}" }
end

Kemal.config.host_binding = "127.0.0.1"
Kemal.config.env = ENV["MODE"]? == "custom" ? "development" : "production"
Kemal.config.max_request_body_size = 100_000
Kemal.config.shutdown_message = false
Kemal.run(ENV["PORT"].to_i)
