<?php require '/usr/share/nginx/html/vendor/autoload.php';
$r = new Symfony\Component\HttpFoundation\Request(server: ['REQUEST_URI'=>'/index.phpadmin/dashboard','SCRIPT_NAME'=>'/index.php','SCRIPT_FILENAME'=>'/var/www/index.php','PHP_SELF'=>'/index.php']);
echo 'pathInfo = ', var_export($r->getPathInfo(), true), PHP_EOL;
