#!/usr/bin/perl
# index.cgi
# Display a list of all virtual servers, and links for various types

use HTML::Entities;
require './nginx-lib.pl';
&ReadParse();

my $status_filter = $in{'status_filter'} || 'all';
$status_filter = 'all'
  if ($status_filter ne 'all' &&
      $status_filter ne 'enabled' &&
      $status_filter ne 'disabled');
my @templates = &list_templates();
my $selected_template = &clean_template_id($in{'template'} || ($templates[0] ? $templates[0]->{'id'} : ""));
my %template_ids = map { $_->{'id'} => 1 } @templates;
$selected_template = ($templates[0] ? $templates[0]->{'id'} : "")
  if (!$selected_template || !$template_ids{$selected_template});
my $create_server_name = $in{'newserver'} || "";
my $create_document_root = &default_document_root($create_server_name);
my $create_backend_url = &default_backend_url();
my $create_directives = $in{'directives'};
if (!$create_directives && $selected_template) {
  $create_directives = &read_template_content($selected_template);
  my %vars = &template_vars($create_server_name, $create_document_root, $create_backend_url);
  $create_directives = &apply_template_vars($create_directives, %vars);
}

# add virtual servers
my @virts = &get_servers();
foreach $v (@virts) {
  $idx = &indexof($v, @$conf);
  $sn = basename($v);
  my $enabled = -e "$config{'link_dir'}/$sn";
  next if ($status_filter eq 'enabled' && !$enabled);
  next if ($status_filter eq 'disabled' && $enabled);
  $status = '<span style="color:darkgreen">' . $text{'status_enabled'} . '</span>';
  if (!$enabled) {
    $status = $text{'status_disabled'};
  }
  push(@vidx, $sn);
  push(@vstatus, "$status");
  push(@vname, $sn);
  push(@vlink, "edit_server.cgi?editfile=".&urlize($sn));
  push(@vroot, &find_directives($v, 'root'));
  push(@vurl, encode_entities(&find_directives($v, 'server_name')));
}

# Page header
&ui_print_header(undef, $text{'index_title'}, "", undef, 1, 1, undef,
  &restart_button() . "<br>".
  &help_search_link("nginx", "man", "doc", "google"), undef, undef,
  &text('index_version', $nginfo{'version'}));

if ($config{'messages'}) {
  my $message = $config{'messages'};
  $message = &html_escape($message)
    if ($message ne $text{'msg_reload'});
  print '<div style="background:#fffdba; padding:10px; margin:20px 0;">' . $message . '</div>';
}
$config{'messages'} = '';
save_module_config();
&ui_print_header(undef, $text{'index_title'}, "", undef, 1, 1);

@tabs = (['global', 'Global Configuration'], ['existing', 'Existing Virtual Hosts'], ['create', 'Create Virtual Host'], ['templates', $text{'templates_tab'}]);

print ui_tabs_start(\@tabs, 'mode', 'existing');

print ui_tabs_start_tab('mode', 'global');
  $global_icon = { "icon" => "images/nginx_edit.png",
    "name" => $text{'gl_edit'},
    "link" => "edit_server.cgi?editfile=".&urlize($config{'nginx_conf'}) };
  $proxy_icon = { "icon" => "images/edit_proxy.png",
    "name" => $text{'gl_proxy'},
    "link" => "edit_server.cgi?editfile=".&urlize("proxy.conf") };
  $det_icon = { "icon" => "images/nginx_details.png",
    "name" => $text{'gl_details'},
    "link" => "details.cgi" };
  &config_icons($global_icon, $proxy_icon, $det_icon);
print ui_tabs_end_tab('mode', 'global');

print ui_tabs_start_tab('mode', 'existing');
  @links = ( );
  push(@links, &select_all_link("d"), &select_invert_link("d"));
  print &ui_form_start("index.cgi", "get");
  print &ui_hidden("mode", "existing"), "\n";
  my $xnav_existing = &clean_xnavigation($in{'xnavigation'});
  print &ui_hidden("xnavigation", $xnav_existing), "\n" if ($xnav_existing);
  print '<div style="margin-bottom:10px">';
  print $text{'filter_status'} . " ";
  print &ui_select("status_filter", $status_filter,
    [ ['all', $text{'filter_all'}],
      ['enabled', $text{'status_enabled'}],
      ['disabled', $text{'status_disabled'}] ]);
  print " " . &ui_submit($text{'btn_filter'});
  print "</div>\n";
  print &ui_form_end();
  print &ui_form_start("update_server.cgi", "get");
  print &ui_hidden("status_filter", $status_filter), "\n";
  print &ui_hidden("xnavigation", $xnav_existing), "\n" if ($xnav_existing);
  print &ui_links_row(\@links);
  print &ui_columns_start([
    $text{'index_select'},
    $text{'index_status'},
    $text{'index_name'},
#     $text{'index_addr'},
#     $text{'index_port'},
    $text{'index_root'},
    $text{'index_url'} ], 100);
  for($i=0; $i<@vname; $i++) {
    my @cols;
    push(@cols, "$vstatus[$i]");
    push(@cols, "<a href=\"$vlink[$i]\">$vname[$i]</a>");
#     push(@cols, &html_escape($vaddr[$i]));
#     push(@cols, &html_escape($vport[$i]));
    push(@cols, &html_escape($vroot[$i]));
    push(@cols, "<a href=\"//$vurl[$i]\">$vurl[$i]</a>");
    print &ui_checked_columns_row(\@cols, undef,"d", $vidx[$i]);
  }
  print &ui_columns_end();
  print &ui_links_row(\@links);
  print &ui_select("action", "",
    [ ['_none', $text{'opt_select'}], ['enable', $text{'opt_enable'}], ['disable', $text{'opt_disable'}], ['delete', $text{'opt_delete'}] ]);
  print &ui_form_end([ [ "submit", $text{'btn_submit'} ] ]);
print ui_tabs_end_tab('mode', 'existing');

print ui_tabs_start_tab('mode', 'create');
  print &ui_form_start("create_server.cgi", "form-data");
    my $xnav_create = &clean_xnavigation($in{'xnavigation'});
    print &ui_hidden("xnavigation", $xnav_create), "\n" if ($xnav_create);
    print &ui_hidden("config_dirty", "0"), "\n";

    print &ui_table_start($text{'index_create'}, undef, 2);
    print &ui_table_row($text{'create_config_name'},
      &ui_textbox("newserver", $create_server_name, 40, undef, undef,
        "oninput='nginxServerChanged()' autocomplete='off'"));

    print &ui_table_row($text{'template_select'},
      &ui_select("template", $selected_template,
        [ map { [ $_->{'id'}, $_->{'name'} ] } @templates ],
        undef, undef, undef, undef,
        "style='min-width:260px' autocomplete='off' oninput='return nginxTemplateChanged()' onchange='return nginxTemplateChanged()'"));

    print &ui_table_row($text{'create_config'},
      &ui_textarea("directives", $create_directives, 25, 80, undef, undef,
        "style='width:100%' oninput='nginxConfigChanged()'"));

    print &ui_table_end();
  print &ui_form_end([ [ "create", $text{'btn_create'} ] ]);
  foreach my $tmpl (@templates) {
    my $safe_id = $tmpl->{'id'};
    $safe_id =~ s/[^A-Za-z0-9_-]/_/g;
    my $content = &read_template_content($tmpl->{'id'});
    print "<textarea id=\"template_src_$safe_id\" style=\"display:none\">" .
      encode_entities($content) . "</textarea>\n";
  }
  print "<script type=\"text/javascript\">\n";
  print "var nginxRenderedTemplate = '" . &quote_escape($selected_template) . "';\n";
  print <<'EOF';
var nginxConfigDirty = false;
var nginxSelectedTemplate = '';
var nginxTemplateChanging = false;

function nginxField(name) {
  return document.getElementById(name) ||
    (document.getElementsByName(name)[0]) ||
    document.querySelector('[name="' + name + '"]');
}

function nginxSafeId(value) {
  return (value || '').replace(/[^A-Za-z0-9_-]/g, '_');
}

function nginxCleanServerName(value) {
  value = (value || '').replace(/[^A-Za-z0-9_.-]/g, '');
  return value || 'example.com';
}

function nginxDefaultRoot(name) {
  return '/var/www/' + nginxCleanServerName(name);
}

function nginxTemplateVars() {
  var server = nginxField('newserver');
  var serverName = nginxCleanServerName(server ? server.value : '');
  var documentRoot = nginxDefaultRoot(serverName);
  var backendUrl = 'http://127.0.0.1:8080';
  var logName = serverName.replace(/[^A-Za-z0-9_.-]/g, '_');
  var serverNames = serverName.indexOf('www.') === 0 ? serverName : serverName + ' www.' + serverName;
  return {
    server_name: serverName,
    server_names: serverNames,
    document_root: documentRoot,
    project_root: documentRoot,
    public_root: documentRoot + '/public',
    static_root: documentRoot + '/static',
    media_root: documentRoot + '/media',
    backend_url: backendUrl,
    websocket_url: backendUrl,
    uwsgi_socket: 'unix:/run/uwsgi/app.sock',
    php_fpm_socket: 'unix:/run/php/php8.2-fpm.sock',
    access_log: '/var/log/nginx/' + logName + '.access.log',
    error_log: '/var/log/nginx/' + logName + '.error.log'
  };
}

function nginxSetConfigDirty(value) {
  nginxConfigDirty = value;
  var field = nginxField('config_dirty');
  if (field) {
    field.value = value ? '1' : '0';
  }
}

function nginxApplyTemplate(force) {
  var select = nginxField('template');
  var area = nginxField('directives');
  if (!select || !area || (!force && nginxConfigDirty)) {
    return true;
  }
  var source = document.getElementById('template_src_' + nginxSafeId(select.value));
  if (!source) {
    return true;
  }
  var content = source.value;
  var vars = nginxTemplateVars();
  for (var key in vars) {
    content = content.replace(new RegExp('\\{\\{\\s*' + key + '\\s*\\}\\}', 'g'), vars[key]);
  }
  area.value = content;
  nginxSetConfigDirty(false);
  return true;
}

function nginxTemplateChanged() {
  var select = nginxField('template');
  if (!select) {
    return true;
  }
  if (select.value === nginxSelectedTemplate) {
    return true;
  }
  if (!confirm('Replace the current configuration with the selected template? The existing editor content will be cleared.')) {
    nginxTemplateChanging = true;
    select.value = nginxSelectedTemplate;
    nginxTemplateChanging = false;
    return false;
  }
  var area = nginxField('directives');
  if (area) {
    area.value = '';
  }
  nginxSetConfigDirty(false);
  nginxApplyTemplate(true);
  nginxSelectedTemplate = select.value;
  return true;
}

function nginxServerChanged() {
  nginxApplyTemplate(false);
}

function nginxConfigChanged() {
  nginxSetConfigDirty(true);
}

(function() {
  var select = nginxField('template');
  if (!select || !select.addEventListener) {
    return;
  }
  nginxSelectedTemplate = nginxRenderedTemplate;
  if (nginxRenderedTemplate && select.value !== nginxRenderedTemplate) {
    select.value = nginxRenderedTemplate;
  }
  select.addEventListener('input', nginxTemplateChanged);
  select.addEventListener('change', nginxTemplateChanged);
  setInterval(function() {
    if (!nginxTemplateChanging && select.value !== nginxSelectedTemplate) {
      nginxTemplateChanged();
    }
  }, 300);
})();
</script>
EOF
print ui_tabs_end_tab('mode', 'create');

print ui_tabs_start_tab('mode', 'templates');
  my $xnav_templates_value = &clean_xnavigation($in{'xnavigation'});
  my $xnav = $xnav_templates_value ? "&xnavigation=" . &urlize($xnav_templates_value) : "";
  my $add_xnav = $xnav_templates_value ? "?xnavigation=" . &urlize($xnav_templates_value) : "";
  print "<p><a href=\"template_form.cgi$add_xnav\">$text{'template_add'}</a></p>\n";
  if (@templates) {
    print &ui_columns_start([
      $text{'template_name'},
      $text{'template_file'},
      $text{'template_actions'} ], 100);
    foreach my $tmpl (@templates) {
      my $id = &urlize($tmpl->{'id'});
      my @cols;
      push(@cols, &html_escape($tmpl->{'name'}));
      push(@cols, "<tt>" . &html_escape($tmpl->{'id'}) . "</tt>");
      push(@cols,
        "<a href=\"template_form.cgi?template=$id$xnav\">$text{'template_edit'}</a> | " .
        "<a href=\"delete_template.cgi?template=$id$xnav\">$text{'template_delete'}</a>");
      print &ui_columns_row(\@cols);
    }
    print &ui_columns_end();
  }
  else {
    print "<p>$text{'template_none'}</p>\n";
  }
print ui_tabs_end_tab('mode', 'templates');

print ui_tabs_end();

ui_print_footer("/", $text{'index'});
