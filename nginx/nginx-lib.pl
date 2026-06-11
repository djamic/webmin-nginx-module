#!/usr/bin/perl
# nginx-lib.pl
# Common functions for nginx configuration

BEGIN { push(@INC, ".."); };
use WebminCore;
use File::Basename;
&init_config();

# config defaults
$config{'nginx_dir'} = $config{'nginx_dir'} || '/etc/nginx';
$config{'virt_dir'} = $config{'virt_dir'} || "$config{'nginx_dir'}/sites-available";
$config{'link_dir'} = $config{'link_dir'} || "$config{'nginx_dir'}/sites-enabled";
$config{'nginx_conf'} = $config{'nginx_conf'} || "$config{'nginx_dir'}/nginx.conf";
$config{'mime_types'} = $config{'mime_types'} || "$config{'nginx_dir'}/mime.types";

our %nginfo = &get_nginx_info();

sub clean_xnavigation
{
	my ($value) = @_;
	return $value =~ /^\d+$/ ? $value : undef;
}

sub clean_server_id
{
	my ($name) = @_;
	$name ||= "";
	$name =~ s/^\s+//;
	$name =~ s/\s+$//;
	return undef if (!$name || $name =~ /\0/ || $name =~ /\// || $name =~ /\\/);
	return undef if ($name =~ /^\./ || $name =~ /\.\./);
	return undef if ($name !~ /^[A-Za-z0-9_.-]+$/);
	return $name;
}

sub safe_module_redirect
{
	my ($redir) = @_;
	return "" if (!$redir);
	return "" if ($redir =~ /\r|\n/);
	return $redir if ($redir =~ /^\/nginx(?:\/|\?|$)/);
	return $redir if ($redir =~ /^index\.cgi(?:\?|$)/);
	return "";
}

sub normalized_path
{
	my ($path) = @_;
	return undef if (!$path || $path =~ /\0/);
	return &simplify_path($path) if ($path =~ /^\//);
	return undef;
}

sub safe_nginx_path
{
	my ($path, $must_exist) = @_;
	$path = &normalized_path($path);
	return undef if (!$path);
	return undef if ($must_exist && !-f $path);

	my @allowed = grep { $_ } (
		$config{'virt_dir'},
		$config{'link_dir'},
		$config{'nginx_dir'},
		$config{'nginx_conf'},
		$config{'mime_types'},
	);
	foreach my $base (@allowed) {
		$base = &normalized_path($base);
		next if (!$base);
		return $path if (&same_file($base, $path));
		return $path if (&is_under_directory($base, $path));
	}
	return undef;
}

sub server_file_from_id
{
	my ($name, $must_exist) = @_;
	$name = &clean_server_id($name);
	&error("Invalid virtual host file name.") if (!$name);
	my $file = "$config{'virt_dir'}/$name";
	$file = &safe_nginx_path($file, $must_exist);
	&error("Invalid virtual host path.") if (!$file);
	return $file;
}

sub resolve_edit_file
{
	my ($name) = @_;
	&error("Missing file name.") if (!$name || $name =~ /\0/);
	my @candidates;
	if ($name =~ /^\//) {
		push(@candidates, $name);
	}
	else {
		my $clean = &clean_server_id($name);
		&error("Invalid file name.") if (!$clean);
		push(@candidates, "$config{'virt_dir'}/$clean");
		push(@candidates, "$config{'nginx_dir'}/$clean");
	}
	foreach my $candidate (@candidates) {
		my $file = &safe_nginx_path($candidate, 1);
		return $file if ($file);
	}
	&error("File is outside allowed Nginx configuration paths or does not exist.");
}

sub get_template_dir
{
	return ($module_config_directory || "/etc/webmin/nginx") . "/templates";
}

sub get_default_template_dir
{
	return ($module_root_directory || dirname(__FILE__) || ".") . "/default-templates";
}

sub default_template_content
{
return <<'EOF';
server {
    listen 80;
    server_name {{server_name}};

    set $site_root {{document_root}};

    root $site_root;
    index index.html index.htm index.php;

    access_log {{access_log}};
    error_log {{error_log}};

    location / {
        try_files $uri $uri/ =404;
    }
}
EOF
}

sub seed_default_templates
{
	my $dir = &get_template_dir();
	my $source_dir = &get_default_template_dir();
	my @sources;
	if (-d $source_dir) {
		opendir(DEFAULT_TEMPLATES, $source_dir) ||
			&error("Failed to read default template directory $source_dir: $!");
		@sources = sort grep { /\.conf$/ && -f "$source_dir/$_" } readdir(DEFAULT_TEMPLATES);
		closedir(DEFAULT_TEMPLATES);
	}

	if (@sources) {
		foreach my $name (@sources) {
			local $/ = undef;
			open(SOURCE_TEMPLATE, "<", "$source_dir/$name") ||
				&error("Failed to read default template $name: $!");
			my $content = <SOURCE_TEMPLATE>;
			close(SOURCE_TEMPLATE);
			&write_template_content($name, $content);
		}
	}
	else {
		&write_template_content("default.conf", &default_template_content());
	}
}

sub ensure_template_dir
{
	my $dir = &get_template_dir();
	my $created = 0;
	if (!-d $dir) {
		mkdir($dir, 0755) || &error("Failed to create template directory $dir: $!");
		$created = 1;
	}
	&seed_default_templates() if ($created);
	return $dir;
}

sub clean_template_id
{
	my ($id) = @_;
	$id = basename($id || "");
	$id =~ s/[^A-Za-z0-9_.-]//g;
	$id =~ s/^\.+//;
	return undef if (!$id);
	$id .= ".conf" if ($id !~ /\.conf$/);
	return $id;
}

sub template_id_from_name
{
	my ($name) = @_;
	$name ||= "";
	$name =~ s/^\s+//;
	$name =~ s/\s+$//;
	$name =~ s/\.conf$//i;
	$name =~ s/[^A-Za-z0-9_.-]+/_/g;
	$name =~ s/^_+//;
	$name =~ s/_+$//;
	$name ||= "template";
	return &clean_template_id("$name.conf");
}

sub template_name_from_id
{
	my ($id) = @_;
	$id = &clean_template_id($id);
	$id =~ s/\.conf$// if ($id);
	$id =~ s/_/ /g if ($id);
	return $id;
}

sub get_template_file
{
	my ($id) = @_;
	$id = &clean_template_id($id);
	return undef if (!$id);
	return &get_template_dir() . "/" . $id;
}

sub list_templates
{
	my $dir = &ensure_template_dir();
	my @files = sort grep { -f $_ } glob("$dir/*.conf");
	my @rv;
	foreach my $file (@files) {
		my $id = basename($file);
		push(@rv, {
			"id" => $id,
			"name" => &template_name_from_id($id),
			"file" => $file,
		});
	}
	return @rv;
}

sub read_template_content
{
	my ($id) = @_;
	&ensure_template_dir();
	my $file = &get_template_file($id);
	return undef if (!$file || !-f $file);
	local $/ = undef;
	open(TEMPLATE, "<", $file) || &error("Failed to read template $id: $!");
	my $content = <TEMPLATE>;
	close(TEMPLATE);
	return $content;
}

sub write_template_content
{
	my ($id, $content) = @_;
	my $dir = &ensure_template_dir();
	$id = &clean_template_id($id);
	&error("Invalid template name") if (!$id);
	my $file = "$dir/$id";
	$content =~ s/\r//g;
	$content =~ s/\s+\z//;
	$content .= "\n";
	&lock_file($file);
	open(TEMPLATE, ">", $file) || &error("Failed to write template $id: $!");
	print TEMPLATE $content;
	close(TEMPLATE);
	chmod(0644, $file);
	&unlock_file($file);
}

sub delete_template
{
	my ($id) = @_;
	my $file = &get_template_file($id);
	&error("Template not found") if (!$file || !-f $file);
	&lock_file($file);
	unlink($file) || &error("Failed to delete template: $!");
	&unlock_file($file);
}

sub default_document_root
{
	my ($server_name) = @_;
	$server_name ||= "example.com";
	$server_name =~ s/[^A-Za-z0-9_.-]//g;
	return "/var/www/$server_name";
}

sub default_backend_url
{
	return "http://127.0.0.1:8080";
}

sub primary_server_name
{
	my ($server_name) = @_;
	$server_name ||= "example.com";
	$server_name =~ s/^\s+//;
	$server_name =~ s/\s+$//;
	$server_name = (split(/\s+/, $server_name))[0];
	$server_name =~ s/\.conf$//i;
	$server_name =~ s/[^A-Za-z0-9_.-]//g;
	return $server_name || "example.com";
}

sub server_names_for_template
{
	my ($server_name) = @_;
	my $primary = &primary_server_name($server_name);
	return $primary if ($primary =~ /^www\./);
	return "$primary www.$primary";
}

sub log_name_for_server
{
	my ($server_name) = @_;
	my $log_name = &primary_server_name($server_name);
	$log_name =~ s/[^A-Za-z0-9_.-]/_/g;
	return $log_name;
}

sub template_vars
{
	my ($server_name, $document_root, $backend_url) = @_;
	$server_name = &primary_server_name($server_name);
	$document_root ||= &default_document_root($server_name);
	$backend_url ||= &default_backend_url();
	my $log_name = &log_name_for_server($server_name);
	return (
		"server_name" => $server_name,
		"server_names" => &server_names_for_template($server_name),
		"document_root" => $document_root,
		"project_root" => $document_root,
		"public_root" => "$document_root/public",
		"static_root" => "$document_root/static",
		"media_root" => "$document_root/media",
		"backend_url" => $backend_url,
		"websocket_url" => $backend_url,
		"uwsgi_socket" => "unix:/run/uwsgi/app.sock",
		"php_fpm_socket" => "unix:/run/php/php8.2-fpm.sock",
		"access_log" => "/var/log/nginx/$log_name.access.log",
		"error_log" => "/var/log/nginx/$log_name.error.log",
	);
}

sub apply_template_vars
{
	my ($content, %vars) = @_;
	foreach my $key (keys %vars) {
		my $value = $vars{$key};
		$content =~ s/\{\{\s*\Q$key\E\s*\}\}/$value/ge;
	}
	return $content;
}

# simple list of files in sites-available or conf.d
sub get_servers
{
	my $dir = "$config{'virt_dir'}";
	my @files = grep { -f $_ && &clean_server_id(basename($_)) } glob("$dir/*");
	return @files;
}

# gets info from running nginx
sub get_nginx_info
{
	my $nginx = $config{'nginx_path'} || "/usr/sbin/nginx";
	my $info = &backquote_command(quotemeta($nginx)." -V 2>&1");
	my @args = split(/--/,$info);
	my %vars;
	my $i = 0;
	foreach (@args) {
		if ($_ =~ /version/) {
			my @a = split(/\//,$_);
			my @ver = split(' ',@a[1]);
			$vars{'version'} = @ver[0];
		}
		elsif ($_ =~ /=/) {
			my @a = split(/=/,$_);
			$vars{@a[0]} = @a[1];
		}
		else {
			$vars{"extra_info-$i"} = $_;
			$i++;
		}
	}
	return %vars;
}

sub is_nginx_running
{
	my $pidfile = &get_pid_file();
	return &check_pid_file($pidfile);
}

sub get_pid_file
{
# what about when the pid isnt in config or nginx?
	return $config{'pid_file'} if ($config{'pid_file'});
	return $nginfo{'pid-path'} if ($nginfo{'pid-path'});
}

sub restart_button
{
	my $rv;
	$args = "redir=".&urlize(&this_url());
	my @rv;
	if (&is_nginx_running()) {
		push(@rv, "<a href=\"reload.cgi?$args\">$text{'nginx_apply'}</a>\n");
		#push(@rv, "<a href=\"restart.cgi?$args\">$text{'nginx_restart'}</a>\n");
		push(@rv, "<a href=\"stop.cgi?$args\">$text{'nginx_stop'}</a>\n");
	}
	else {
		push(@rv, "<a href=\"start.cgi?$args\">$text{'nginx_start'}</a>\n");
	}
	return join("<br>\n", @rv);
}

# Attempts to stop the running nginx process
sub stop_nginx
{
	my ($out,$cmd);
	if ($config{'stop_cmd'} == 1) {
		$cmd = "/etc/init.d/nginx stop";
	}
	elsif ($config{'stop_cmd'} == 2) {
		# use nginx_path
		$cmd = quotemeta($config{'nginx_path'})." -s quit";
	}
	elsif ($config{'stop_cmd'}) {
		# use the configured stop command
		$cmd = $config{'stop_cmd'};
	}

	if ($cmd) {
		$out = &backquote_logged("($cmd) 2>&1");
		if ($?) {
			return "<pre>".&html_escape($out)."</pre>";
		}
	}
	else {
		# kill the process if nothing else works
		my $pid = &is_nginx_running() || return &text('stop_epid');
		&kill_logged('TERM', $pid) || return &text('stop_esig', $pid);
	}
	return undef;
}

# Attempts to start nginx
sub start_nginx
{
	my ($out,$cmd);
	# stop nginx if running
	if (&is_nginx_running()) {
		my $err = &stop_nginx();
		&error($err) if ($err);
		&webmin_log("stop");
	}

	if ($config{'start_cmd'} == 1) {
		$cmd = "/etc/init.d/nginx start";
	}
	elsif ($config{'start_cmd'} == 2) {
		# use nginx_path
		$cmd = quotemeta($config{'nginx_path'});
	}
	elsif ($config{'start_cmd'}) {
		# use the configured start command
		$cmd = $config{'start_cmd'};
	}
	else {
		$cmd = quotemeta($config{'nginx_path'});
	}

	&clean_environment();
	$out = &backquote_logged("($cmd) 2>&1");
	&reset_environment();
	if ($?) {
		return "<pre>".&html_escape($out)."</pre>";
	}
	return undef;
}

# Attempts to reload config files
sub reload_nginx
{
	my ($out,$cmd);
	if ($config{'apply_cmd'} == 1) {
		$cmd = "/etc/init.d/nginx reload";
	}
	elsif ($config{'apply_cmd'} == 2) {
		# use nginx_path
		$cmd = quotemeta($config{'nginx_path'})." -s reload";
	}
	else {
		# restart nginx
		&start_nginx();
		return undef;
	}

	&clean_environment();
	$out = &backquote_logged("($cmd) 2>&1");
	&reset_environment();
	if ($?) {
		return "<pre>".&html_escape($out)."</pre>";
	}
}

# test config files
sub test_config
{
	return undef;
	if ($config{'test_config'} == 1) {
		my $out = &backquote_command("(/etc/init.d/nginx configtest) 2>&1");
		if ($out =~ /failed/) {
			return "<pre>".&html_escape($out)."</pre>";
		}
		else {
#    elsif ($out =~ /successful/) {
			return undef;
		}
		return $text{'test_err'};
	}
	return undef;
}

# find_directive(file, name)
# Returns the values of directives matching some name
sub find_directives
{
  local ($file, $name) = @_;
  local %config;
  local $skip = 1;
  &open_readfile(CONF, $file);
  while ($line = <CONF>) {
    $line =~ s/^\s*#.*$//g;
    if ($line =~ /server \{$/) {
      $skip = 0;
    }
    if ($line =~ /}$/) {
      $skip = 1;
    }
    next if $skip;
    if ($line =~ /^\s*(\w+)\s*(\S+).*;$/) {
      if (!$config{$1}) {
        $config{$1} = $2;
      }
    }
  }
  close(CONF);

  return $config{$name};
}

# Creates a link in the debian-style link directory for a new website's file
sub create_webfile_link
{
	my ($file, @array) = @_;
	$file = &safe_nginx_path($file, 1);
	return "Invalid virtual host file path." if (!$file);
	my $dir = "$config{'link_dir'}";
	my $name = basename($file);
	return "Invalid virtual host file name." if (!&clean_server_id($name));
	my $link = "$dir/$name";
	return "Invalid enabled-site link path." if (!&safe_nginx_path($link, 0));
	&lock_file($file);
	symlink($file, $link);
	&unlock_file($file);
  # test symlink created
  if (!-l $link) {
    return "The link for $_ was not removed.";
  }
}

# delete link to sites available
sub delete_webfile_link
{
	my ($file, @array) = @_;
	$file = &safe_nginx_path($file, 0);
	return "Invalid virtual host file path." if (!$file);
	my $dir = "$config{'link_dir'}";
	my $name = basename($file);
	return "Invalid virtual host file name." if (!&clean_server_id($name));
	my $link = "$dir/$name";
	return "Invalid enabled-site link path." if (!&safe_nginx_path($link, 0));
	# test if symlink already deleted
	if (!-l $link) {
		return undef;
	}
	&lock_file($link);
	unlink($link);
	&unlock_file($link);
	# test symlink deleted
	if (-l $link) {
		return "The link for $_ was not removed.";
	}
}

# turns list of icons into link,text,icon table
sub config_icons
{
	local (@titles, @links, @icons);
	for($i=0; $i<@_; $i++) {
		push(@links, $_[$i]->{'link'});
		push(@titles, $_[$i]->{'name'});
		push(@icons, $_[$i]->{'icon'});
	}
	&icons_table(\@links, \@titles, \@icons, 3);
	print "<p>\n";
}

#gives this url
sub this_url
{
	my $url;
	$url = $ENV{'SCRIPT_NAME'};
	if ($ENV{'QUERY_STRING'} ne "") { $url .= "?$ENV{'QUERY_STRING'}"; }
	return $url;
}

1;
