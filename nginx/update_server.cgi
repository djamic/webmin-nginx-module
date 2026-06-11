#!/usr/bin/perl
# Update virtual servers (enable, disable, delete)

require './nginx-lib.pl';
&ReadParse();


my @serv = grep { length($_) } split(/\0/,$in{'d'});
my $dir = "$config{'virt_dir'}";
my $link_dir = "$config{'link_dir'}";
my $action = $in{'action'};
my $status_filter = $in{'status_filter'} || 'all';
my @redirect_params = ("mode=existing");

if ($status_filter eq 'enabled' || $status_filter eq 'disabled') {
  push(@redirect_params, "status_filter=" . &urlize($status_filter));
}
my $xnav = &clean_xnavigation($in{'xnavigation'});
push(@redirect_params, "xnavigation=" . &urlize($xnav))
  if ($xnav);
my $redirect_url = "?" . join("&", @redirect_params);

if ($action eq '_none') {
  return &redirect($redirect_url);
}
&error("Invalid action.") if ($action ne 'enable' &&
                             $action ne 'disable' &&
                             $action ne 'delete');
return &redirect($redirect_url) if (!@serv);

foreach (@serv) {
  my $server_id = &clean_server_id($_);
  &error("Invalid virtual host file name.") if (!$server_id);
  my $file = &server_file_from_id($server_id, 1);

  if ($action eq 'enable') {
    # create symlink
    my $err = &create_webfile_link($file);
    &error($err) if ($err);
  }

  if ($action eq 'disable') {
    # remove symlink
    my $err = &delete_webfile_link($file);
    &error($err) if ($err);
  }

  if ($action eq 'delete') {
    # delete file
    unlink($file);
    # test if file was deleted
    if (-e $file) {
      &error("The virtual server $server_id was not deleted.");
    }
    # remove symlink
    my $err = &delete_webfile_link($file);
    &error($err) if ($err);
  }

  &webmin_log($action, 'nginx_server', $file);
}

$config{'messages'} = $text{'msg_reload'};
save_module_config();
&redirect($redirect_url);
